#ifndef BCWB_RECOVERY_H
#define BCWB_RECOVERY_H

#include "preview.h"

#define OP_ROOT "SYS:Temp/BCWBUpdate/Operation"
#define UPDATE_LOG "SYS:Temp/BCWBUpdate.log"
#define RECOVERY_HELP "SYS:Locale/Help/BCWBUpdate-Recovery.txt"

struct recovery {
    struct step *steps;
    size_t count, current;
    bool backup;
};

void package_path(char path[PATH_CAP], size_t step_index);
/* load_recovery returns count=0 for a normal launch. Caller frees steps.
   current==count means only cleanup remains. Never repeat a completed step. */
bool load_recovery(struct recovery *record, char version[VERSION_CAP], struct problem *error);
bool save_recovery(const struct recovery *record, struct problem *error);
bool complete_step(struct recovery *record, struct problem *error);
bool clear_recovery(struct problem *error);
bool flush_system(struct problem *error);
bool prepare_backup(const struct preview *preview, void (*status)(void *,const char *),
                    void *context, struct problem *error);

#endif
