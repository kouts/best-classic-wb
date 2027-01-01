#ifndef BCWB_SELF_REPLACE_H
#define BCWB_SELF_REPLACE_H

#include "preview.h"
#include "recovery.h"

#define UPDATER_REL "System/BCWBUpdate"
#define UPDATER_PATH "SYS:" UPDATER_REL
#define UPDATER_FALLBACK OP_ROOT "/BCWBUpdate.old"
#define UPDATER_COPY OP_ROOT "/BCWBUpdate.old.new"
#define UPDATER_DISPLACED OP_ROOT "/BCWBUpdate.displaced"

enum live_updater { LIVE_MISSING, LIVE_ORIGINAL, LIVE_REPLACEMENT, LIVE_UNEXPECTED };

struct promotion {
    enum live_updater live;
    bool saved, displaced;
};

struct promotion_io {
    void *context;
    bool (*save_original)(void *context, struct problem *error);
    bool (*retire_original)(void *context, bool duplicate, struct problem *error);
    bool (*install_ready)(void *context, struct problem *error);
    bool (*restore_original)(void *context, struct problem *error);
    bool (*flush)(void *context, struct problem *error);
};

bool promote_updater(struct promotion state, const struct promotion_io *io, struct problem *error);
enum live_updater classify_updater(bool present, bool saved, bool displaced,
                                   bool matches_saved, bool matches_ready);

#endif
