// SPDX-License-Identifier: GPL-2.0-only
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "../driver/exposure.h"

static unsigned char raw[480 * 640];

static void load(const char *path) {
    FILE *f = fopen(path, "rb");
    assert(f && fread(raw, 1, sizeof raw, f) == sizeof raw);
    assert(fgetc(f) == EOF && !fclose(f));
}

int main(int argc, char **argv) {
    for (int auto_mode = 0; auto_mode <= 1; auto_mode++) {
        exposure_reset(1, auto_mode);
        memset(raw, 96, sizeof raw);
        if (argc == 3)
            load(argv[1]);
        for (int i = 0; i < 60; i++)
            assert(!exposure_update(raw));
        memset(raw, 252, sizeof raw);
        if (argc == 3)
            load(argv[2]);
        assert(exposure_update(raw) && guard.limited);
        for (int i = 0; i < 60; i++)
            exposure_update(raw);
        assert(guard.exposure == 1 && !exposure_update(raw));
        memset(raw, 80, sizeof raw);
        for (int i = 0; i < 800; i++)
            exposure_update(raw);
        assert(!guard.limited && guard.exposure == 64 && guard.automatic == auto_mode);
    }
    exposure_reset(0, 0);
    memset(raw, 100, sizeof raw);
    for (int i = 0; i < 40; i++) {
        raw[640*i] = 236;
        raw[640*i+2] = 0;
    }
    for (int i = 0; i < 5; i++)
        assert(!exposure_update(raw));
    assert(exposure_update(raw) && guard.limited && guard.exposure == 131);
    puts("PASS exposure guard");
}
