#include "self_replace.h"

enum live_updater classify_updater(bool present, bool saved, bool displaced,
                                   bool matches_saved, bool matches_ready)
{
    if (!present)
        return LIVE_MISSING;
    /* Matching bytes alone do not prove promotion. A fresh metadata-only update still needs a copy. */
    if (!saved)
        return LIVE_ORIGINAL;
    if (matches_ready && (!matches_saved || displaced))
        return LIVE_REPLACEMENT;
    return matches_saved ? LIVE_ORIGINAL : LIVE_UNEXPECTED;
}

static bool recover_promotion(const struct promotion_io *io, struct problem *error)
{
    struct problem restore = {0};
    if (!io->restore_original(io->context, &restore)) {
        struct problem cause = *error;
        problem(error, "%s Recovery copy: " UPDATER_FALLBACK ". %s", cause.text, restore.text);
    }
    return false;
}

bool promote_updater(struct promotion state, const struct promotion_io *io, struct problem *error)
{
    if (state.live == LIVE_UNEXPECTED || (!state.saved && state.displaced))
        return problem(error, "Unexpected BCWBUpdate files. Keep the operation files and see " RECOVERY_HELP ".");
    if (state.live == LIVE_REPLACEMENT) {
        if (!state.saved)
            return problem(error, "The original BCWBUpdate recovery copy is missing. See " RECOVERY_HELP ".");
        return io->flush(io->context, error);
    }
    if (!state.saved) {
        if (state.live != LIVE_ORIGINAL)
            return problem(error, UPDATER_PATH " and its recovery copy are missing. See " RECOVERY_HELP ".");
        if (!io->save_original(io->context, error))
            return false;
    }
    /* Checkpoint a known launchable copy before opening a gap at the installed path. */
    if (!io->flush(io->context, error))
        return false;
    if (state.live == LIVE_ORIGINAL &&
        (!io->retire_original(io->context, state.displaced, error) || !io->flush(io->context, error)))
        return recover_promotion(io, error);
    if (!io->install_ready(io->context, error))
        return recover_promotion(io, error);
    return io->flush(io->context, error);
}
