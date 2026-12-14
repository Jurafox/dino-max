// SPDX-License-Identifier: GPL-2.0-only
/* Modified 2026-12-14 for Dino Max. USB routines and register tables adapted
 * from m560x r525. Copyright (C) 2005 m5603x Linux Driver Project,
 * 2006 Willem Duinker, 2008 Ilyes Gouta. See LICENSE. */
static int readreg(libusb_device_handle *h, int op, int index) {
    unsigned char v;
    int r = libusb_control_transfer(h, 0xc0, 4, op, index, &v, 1, 500);
    if (r != 1) {
        fprintf(stderr, "%04x %s\n", index, libusb_error_name(r));
        return -1;
    }
    fprintf(stderr, "%04x=%02x ", index, v);
    return v;
}
static void probe(libusb_device_handle *h) {
    int regs[] = {0x8140, 0x8172, 0x8174, 0x8180, 0x8181, 0xffe, 0xfff, 0x8170};
    for (int i = 0; i < 8; i++)
        readreg(h, 0x14, regs[i]);
    int ids[] = {0xa42, 0xb42, 0x1c42, 0x1d42};
    for (int i = 0; i < 4; i++)
        if (readreg(h, 0x18, ids[i]) < 0)
            break;
    fprintf(stderr, "\n");
}
#include <unistd.h>
static libusb_device_handle *dev;
static void wr(int reg, unsigned char v) {
    int r = libusb_control_transfer(dev, 0x40, 4, 0x13, reg, &v, 1, 500);
    check(r);
    if (r != 1)
        exit(1);
}
static int rd(int reg) {
    unsigned char v;
    int r = libusb_control_transfer(dev, 0xc0, 4, 0x14, reg, &v, 1, 500);
    check(r);
    if (r != 1)
        exit(1);
    return v;
}
static int base;
static void pins(int low) { wr(0x8176, base | low); }
static void startbus(void) {
    pins(0);
    pins(2);
    pins(6);
}
static void endbus(void) {
    pins(6);
    pins(2);
    pins(0);
}
static int bitio(int b) {
    int low = b ? 0 : 2;
    pins(4 | low);
    pins(low);
    int val = b == 2 ? !!(rd(0x8177) & 2) : 0;
    pins(4 | low);
    return val;
}
static int sendbyte(int b) {
    for (int i = 7; i >= 0; i--)
        bitio((b >> i) & 1);
    return bitio(2);
}
static int sensor(int reg) {
    startbus();
    int nack = sendbyte(0x42);
    nack |= sendbyte(reg);
    endbus();
    startbus();
    nack |= sendbyte(0x43);
    int v = 0;
    for (int i = 0; i < 8; i++)
        v = v * 2 + bitio(2);
    bitio(1);
    endbus();
    fprintf(stderr, "%02x=%02x nack=%d\n", reg, v, nack);
    return v;
}
static int identify(void) {
    base = rd(0x8176) & ~6;
    pins(0);
    wr(0x8177, rd(0x8177) & ~6);
    fprintf(stderr, "bus %02x\n", rd(0x8177));
    int id = sensor(10);
    id = id * 256 + sensor(11);
    sensor(28);
    sensor(29);
    return id;
}
static void sw(int reg, int value) {
    startbus();
    int err = sendbyte(0x42);
    err |= sendbyte(reg);
    err |= sendbyte(value);
    endbus();
    if (err)
        fprintf(stderr, "NACK %02x\n", reg);
    if (reg == 18 && value == 128)
        usleep(30000);
}
#include "init.h"
