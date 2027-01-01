#ifndef BCWB_APPLY_DOS_H
#define BCWB_APPLY_DOS_H

#include "offline_dos.h"

struct apply_progress {
    struct offline_progress archive;
    void (*step)(void *context, const struct step *release, size_t index, size_t count,
                 unsigned percent, const char *description);
};

bool start_update_log(const char *version, bool backup, struct problem *error);
bool update_log(struct problem *error, const char *format, ...);
bool apply_pending(struct recovery *record, const struct apply_progress *progress, struct problem *error);
bool finish_operation(const struct recovery *record, struct problem *error);

#endif
