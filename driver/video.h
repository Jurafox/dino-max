// SPDX-License-Identifier: GPL-2.0-only
// Modified 2026-12-14 for Dino Max. Protocol reference copyright (C) 2007 Franck Bourdonnec. See LICENSE.
// The Dino sends a two-byte prefix after the per-packet header.
static int live, exposure_pending;
static unsigned char rgb[640 * 480 * 3];
static void decode(void) {
    for (int y = 0; y < 480; y++)
        for (int x = 0; x < 640; x++) {
            int i = y * 640 + x;
            int l = x ? -1 : 1, r = x < 639 ? 1 : -1, u = y ? -640 : 640, d = y < 479 ? 640 : -640;
            unsigned char *p = frame + i, *q = rgb + 3 * i;
            int c = (y & 1) ? 0 : 2;
            if ((x ^ y) & 1) {
                q[1] = *p;
                q[c] = (p[l] + p[r]) / 2;
                q[2 - c] = (p[u] + p[d]) / 2;
            } else {
                q[c] = *p;
                q[1] = (p[l] + p[r] + p[u] + p[d]) / 4;
                q[2 - c] = (p[u + l] + p[u + r] + p[d + l] + p[d + r]) / 4;
            }
        }
}
static void output(void) {
    decode();
    if (live) {
        if (!exposure_pending && exposure_update(frame))
            exposure_pending = 1;
        publish(rgb);
    } else {
        char name[64];
        snprintf(name, sizeof name, "dino-%ld-%d.ppm", (long)getpid(), count);
        FILE *f = fopen(name, "wbx");
        if (!f) {
            perror(name);
            stopping = 1;
            return;
        }
        fprintf(f, "P6\n640 480\n255\n");
        size_t bytes = fwrite(rgb, 1, sizeof rgb, f);
        if (fclose(f) || bytes != sizeof rgb) {
            stopping = 1;
            return;
        }
        fprintf(stderr, "%s\n", name);
    }
    count++;
}
static void packet(unsigned char *p, size_t n) {
    if (!n) {
        if (synced && used == sizeof frame && (live || count < 3))
            output();
        synced = 1;
        used = 0;
        return;
    }
    packets++;
    if (n < 4 || memcmp(p, "\xff\xff\xff\xff", 4)) {
        errors++;
        synced = 0;
        return;
    }
    if (!synced || n == 4)
        return;
    p += 4;
    n -= 4;
    if (!used) {
        if (n < 2 || p[0] != 255 || p[1] != 255) {
            synced = 0;
            return;
        }
        p += 2;
        n -= 2;
    }
    if (n > sizeof frame - used) {
        synced = 0;
        errors++;
        return;
    }
    memcpy(frame + used, p, n);
    used += n;
}
