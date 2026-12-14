// SPDX-License-Identifier: GPL-2.0-only
// Keep the USB event loop independent of slow GUI and pipe consumers.
#include <pthread.h>
static pthread_mutex_t lock = PTHREAD_MUTEX_INITIALIZER;
static pthread_cond_t ready = PTHREAD_COND_INITIALIZER;
static unsigned char latest[640 * 480 * 3], outgoing[640 * 480 * 3];
static int pending, ending;
static pthread_t writer;

static void publish(const unsigned char *data) {
    pthread_mutex_lock(&lock);
    memcpy(latest, data, sizeof latest);
    pending = 1;
    pthread_cond_signal(&ready);
    pthread_mutex_unlock(&lock);
}

static void *send_frames(void *unused) {
    (void)unused;
    for (;;) {
        pthread_mutex_lock(&lock);
        while (!pending && !ending)
            pthread_cond_wait(&ready, &lock);
        if (ending) {
            pthread_mutex_unlock(&lock);
            break;
        }
        memcpy(outgoing, latest, sizeof latest);
        pending = 0;
        pthread_mutex_unlock(&lock);
        if (fwrite(outgoing, 1, sizeof outgoing, stdout) != sizeof outgoing) {
            interrupted = 1;
            break;
        }
    }
    return NULL;
}
