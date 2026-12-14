// SPDX-License-Identifier: GPL-2.0-only
/* Modified 2026-12-14 for Dino Max. USB routines and register tables adapted
 * from m560x r525. Copyright (C) 2005 m5603x Linux Driver Project,
 * 2006 Willem Duinker, 2008 Ilyes Gouta. See LICENSE. */
// Packet format and vendor reads from the m560x project (see LICENSE)
#include <libusb.h>
#include <signal.h>
#include <stdatomic.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>

enum { N = 32, PACKETS = 32, MAX = 3072 };
static unsigned char buffers[N][PACKETS * MAX], frame[640 * 480];
static _Atomic int interrupted;
static void request_stop(int sig) {
    (void)sig;
    interrupted = 1;
}
static int active, stopping, synced, count, errors, packets;
static size_t used;

#include "exposure.h"
#include "stream.h"
#include "video.h"
static void done(struct libusb_transfer *t) {
    active--;
    if (stopping)
        return;
    if (t->status == LIBUSB_TRANSFER_NO_DEVICE) {
        stopping = 1;
        return;
    }
    if (t->status != LIBUSB_TRANSFER_COMPLETED) {
        errors++;
        synced = 0;
    } else
        for (int i = 0; i < t->num_iso_packets; i++) {
            struct libusb_iso_packet_descriptor *d = &t->iso_packet_desc[i];
            if (d->status) {
                errors++;
                synced = 0;
                continue;
            }
            packet(libusb_get_iso_packet_buffer_simple(t, i), d->actual_length);
        }
    if (!libusb_submit_transfer(t))
        active++;
    else
        stopping = 1;
}

static void check(int r) {
    if (r < 0) {
        fprintf(stderr, "%s\n", libusb_error_name(r));
        exit(1);
    }
}

#include "probe.h"
#include <poll.h>
static int low_profile(void) {
    const char *value = getenv("DINO_MAX_LOW");
    return value && !strcmp(value, "1");
}

static void apply_exposure(void) {
    sw(0x13, 0xa0);
    sw(0, guard.limited ? 0 : guard.gain);
    sw(0x10, guard.exposure);
    if (guard.automatic && !guard.limited)
        sw(0x13, 0xa1);
}

static void exposure_command(void) {
    struct pollfd input = {STDIN_FILENO, POLLIN, 0};
    char cmd;
    if (poll(&input, 1, 0) <= 0 || !(input.revents & POLLIN) || read(0, &cmd, 1) != 1)
        return;
    if (cmd == 'A' || cmd == 'M') {
        exposure_reset(low_profile(), cmd == 'A');
        apply_exposure();
        sensor(0x13);
        sensor(0x10);
    } else if (cmd == '?')
        sensor(0x10);
}
int main(int argc, char **argv) {
    if (argc == 2 && !strcmp(argv[1], "test")) {
        unsigned char p[1030] = {255, 255, 255, 255, 255, 255};
        packet(p, 0);
        packet(p, 1030);
        for (int i = 1; i < 300; i++)
            packet(p, 1028);
        if (!synced || used != sizeof frame)
            return 1;
        decode();
        packet(p, 5);
        return synced;
    }
    signal(SIGPIPE, SIG_IGN);
    signal(SIGTERM, request_stop);
    signal(SIGINT, request_stop);
    live = argc == 2 && !strcmp(argv[1], "live");
    int alt = live ? 1 : argc >= 2 ? atoi(argv[1]) : 0;
    if (alt < 0 || alt > 3)
        return 2;
    check(libusb_init(NULL));
    libusb_device **list;
    ssize_t len = libusb_get_device_list(NULL, &list);
    check(len);
    libusb_device_handle *h = NULL;
    for (ssize_t i = 0; i < len; i++) {
        struct libusb_device_descriptor d;
        if (!libusb_get_device_descriptor(list[i], &d) && d.idVendor == 0xcdef &&
            d.idProduct == 0x7640) {
            check(libusb_open(list[i], &h));
            break;
        }
    }
    libusb_free_device_list(list, 1);
    if (!h) {
        fprintf(stderr, "No cdef:7640\n");
        return 1;
    }
    check(libusb_claim_interface(h, 0));
    unsigned char sig[24] = {0};
    int nr = libusb_control_transfer(h, 0xc0, 4, 0x12, 0, sig, 24, 500);
    fprintf(stderr, "features %d: %02x %02x %02x %02x\n", nr, *sig, sig[1], sig[2], sig[3]);
    readreg(h, 0x14, 0x8170);
    unsigned char status = 0;
    int r = libusb_control_transfer(h, 0xc0, 4, 0x14, 0x8140, &status, 1, 500);
    check(r);
    if (r != 1)
        return 1;
    fprintf(stderr, "0x8140 = %02x\n", status);
    if (argc == 2 && !strcmp(argv[1], "probe"))
        probe(h);
    if (nr != 24 || memcmp(sig, "\x03\x56\xaa\x55", 4))
        return 1;
    dev = h;
    if (argc == 2 && !strcmp(argv[1], "regs")) {
        int a[] = {0x8100, 0x8180, 0x8181, 0x8000, 0x8002, 0x8004,
                   0x806a, 0x8140, 0x8170, 0x8176, 0x8177};
        for (int j = 0; j < 11; j++) {
            fprintf(stderr, "%04x ", a[j]);
            for (int i = 0; i < 4; i++)
                fprintf(stderr, "%02x ", rd(a[j]));
            fprintf(stderr, "\n");
        }
    }
    if (argc == 2 && !strcmp(argv[1], "id")) {
        wr(0x8180, 9);
        wr(0x8181, 0);
        usleep(30000);
        identify();
    }
    if (alt && (status == 0x82 || status == 0x86)) {
        wr(0x8180, 9);
        wr(0x8181, 0);
        usleep(100000);
        if (identify() != 0x7648 && identify() != 0x7648)
            return 1;
        wr(0x8140, 0x82);
        bridge();
        int size = (1152 - alt * 128) * 3;
        struct libusb_transfer *ts[N] = {0};
        setup();
        exposure_reset(low_profile(), 0);
        if (low_profile()) {
            sw(0, 0);
            sw(0x10, 0x40);
        }
        if (argc == 3 && !strcmp(argv[2], "red")) {
            sw(2, 0xc0);
        }
        sensor(0);
        sensor(0x10);
        fprintf(stderr, "DSP %02x\n", rd(0x8000));
        if (live && pthread_create(&writer, NULL, send_frames, NULL))
            return 1;
        check(libusb_set_interface_alt_setting(h, 0, alt));
        wr(0x8000, 0x68);
        wr(0x806a, rd(0x806a) & 0xf0);
        wr(0x8147, 16);
        wr(0x8147, 0);
        wr(0x806a, rd(0x806a) | 15);
        wr(0x8000, 8);
        for (int i = 0; i < N; i++) {
            ts[i] = libusb_alloc_transfer(PACKETS);
            if (!ts[i])
                break;
            libusb_fill_iso_transfer(ts[i], h, 0x81, buffers[i], size * PACKETS, PACKETS, done,
                                     NULL, 1000);
            libusb_set_iso_packet_lengths(ts[i], size);
            r = libusb_submit_transfer(ts[i]);
            if (r) {
                fprintf(stderr, "%s\n", libusb_error_name(r));
                break;
            }
            active++;
        }
        wr(0x8180, 9);
        wr(0x8100, 0x15);
        wr(0x806a, 0x3f);
        wr(0x8000, 8);
        wr(0xfe2, 1);
        wr(0xff9, 1);
        wr(0xff8, 1);
        wr(0xff7, 1);
        time_t end = time(NULL) + 2;
        while (active && !interrupted && !stopping && (live || (count < 3 && time(NULL) < end))) {
            struct timeval tv = {0, 100000};
            if (libusb_handle_events_timeout(NULL, &tv) < 0)
                break;
            // Sensor writes can pump libusb events. Keep them outside done().
            if (live && !stopping && exposure_pending) {
                exposure_pending = 0;
                apply_exposure();
            }
            if (live && !stopping && getenv("DINO_MAX_CONTROL"))
                exposure_command();
        }
        if (!stopping)
            fprintf(stderr, "DSP=%x EPA=%x BBUF=%x EPSET=%x %x\n", rd(0x8000), rd(0x8147),
                    rd(0x806a), rd(0x8142), rd(0x8143));
        stopping = 1;
        for (int i = 0; i < N; i++)
            if (ts[i])
                libusb_cancel_transfer(ts[i]);
        while (active)
            check(libusb_handle_events(NULL));
        for (int i = 0; i < N; i++)
            if (ts[i])
                libusb_free_transfer(ts[i]);
        wr(0x8000, 0x48);
        check(libusb_set_interface_alt_setting(h, 0, 0));
        wr(0x8140, status);
        if (live) {
            pthread_mutex_lock(&lock);
            ending = 1;
            pthread_cond_signal(&ready);
            pthread_mutex_unlock(&lock);
            pthread_join(writer, NULL);
        }
        fprintf(stderr, "%d packets, %d errors, %d frames\n", packets, errors, count);
    }
    check(libusb_release_interface(h, 0));
    libusb_close(h);
    libusb_exit(NULL);
    return alt && count < 3;
}
