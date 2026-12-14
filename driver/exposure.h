// SPDX-License-Identifier: GPL-2.0-only
// Evaluate complete Bayer frames only. Never change samples or RGB values.
struct exposure_guard {
    int limit, gain, exposure, automatic, limited, settle, clear;
};
static struct exposure_guard guard;

static void exposure_reset(int low, int automatic) {
    guard = (struct exposure_guard){.limit = low ? 64 : 131, .gain = low ? 0 : 32,
                                    .exposure = low ? 64 : 131, .automatic = automatic,
                                    .settle = 5};
}

static int exposure_update(const unsigned char *raw) {
    if (guard.settle) {
        guard.settle--;
        return 0;
    }
    int high = 0, near = 0, jumps = 0;
    for (int y = 0; y < 480; y++, raw += 640) {
        for (int x = 0; x < 640; x++) {
            high += raw[x] >= 240;
            near += raw[x] >= 180;
            // Compare neighbours of the same colour, never across a row boundary.
            if (x >= 2 && raw[x] < 20 && raw[x-2] >= 232)
                jumps++;
        }
    }
    // Archived clean frame: 21 high samples, no wraps. Affected: 39813 and 9992.
    if (high >= 768 || jumps >= 32) {
        guard.clear = 0;
        if (guard.limited && guard.exposure == 1)
            return 0;
        if (guard.limited || (!guard.automatic && !guard.gain))
            guard.exposure /= 2;
        guard.limited = 1;
    } else if (guard.limited && near < 308) {
        if (++guard.clear < 30)
            return 0;
        if (guard.exposure < guard.limit) {
            guard.exposure += (guard.exposure + 3) / 4;
            if (guard.exposure > guard.limit)
                guard.exposure = guard.limit;
        } else {
            guard.limited = 0;
        }
    } else {
        guard.clear = 0;
        return 0;
    }
    guard.clear = 0;
    guard.settle = 5;
    return 1;
}
