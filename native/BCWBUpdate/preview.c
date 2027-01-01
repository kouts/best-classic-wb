#include "preview.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static bool cancelled(const struct preview_io *io, struct problem *error)
{
    if (!io->cancelled || !io->cancelled(io->context))
        return false;
    problem(error, "Preview cancelled.");
    return true;
}

static bool read_manifest(const struct preview_io *io, bool nested, struct manifest *out, struct problem *error)
{
    size_t length;
    char *bytes = io->manifest(io->context, nested, &length, error);
    if (!bytes)
        return false;
    bool ok = parse_manifest(bytes, length, out, error);
    free(bytes);
    return ok;
}

/* FFS stores the first list of data block addresses in the file header.
 * Callers count headers separately. Each further list needs a full block. */
uint64_t allocated_data(uint64_t bytes, uint64_t block)
{
    if (!bytes || !block)
        return 0;
    uint64_t data = (bytes + block - 1) / block;
    uint64_t pointers = block / 4 > 56 ? block / 4 - 56 : 1;
    return (data + (data - 1) / pointers) * block;
}

/* Working drawers, paths list, log, completion marker and rotating records. */
enum { WORK_BLOCKS = 32 };

static bool verify_update(const struct preview_io *io, const struct manifest *update, bool nested,
                          struct estimate *space, struct problem *error)
{
    uint64_t step = 0, overhead = 0;
    for (size_t i = 0; i < update->operation_count; ++i) {
        const struct operation *op = &update->operations[i];
        ++space->operations[op->action];
        if (op->directory || op->action == REMOVE_FILE)
            continue;
        char member[PATH_CAP + sizeof("Files/")];
        snprintf(member, sizeof(member), "Files/%s", op->path);
        if (cancelled(io, error) || !io->verify(io->context, nested, member, &op->file, false, error))
            return false;
        step += op->file.size;
        overhead += allocated_data(op->file.size, space->block) - op->file.size + space->block;
    }
    for (size_t i = 0; i < update->hook_count; ++i) {
        const struct hook *hook = &update->hooks[i];
        if (cancelled(io, error) || !io->verify(io->context, nested, hook->path, &hook->file, false, error))
            return false;
        step += hook->file.size;
        overhead += allocated_data(hook->file.size, space->block) - hook->file.size + space->block;
    }
    if (step > space->extracted)
        space->extracted = step;
    /* A bound across all steps also covers filesystem allocation differences. */
    space->overhead += overhead;
    return true;
}

static int compare_operations(const void *left, const void *right)
{
    const struct operation *const *a = left, *const *b = right;
    return path_order((*a)->path, (*b)->path);
}

static bool estimate_parents(const struct preview_io *io, const char *path, char previous[PATH_CAP],
                             struct estimate *space, bool backup, struct problem *error)
{
    char parent[PATH_CAP];
    strcpy(parent, path);
    size_t previous_length = strlen(previous);
    /* Sorted paths with a common parent are consecutive, including case variants. */
    for (char *separator = strchr(parent, '/'); separator; separator = strchr(separator + 1, '/')) {
        *separator = '\0';
        size_t length = (size_t)(separator - parent);
        bool seen = false;
        if (length < previous_length && previous[length] == '/') {
            previous[length] = '\0';
            seen = !path_order(parent, previous);
            previous[length] = '/';
        }
        if (!seen && backup) {
            space->backup += space->block;
        } else if (!seen) {
            uint32_t size;
            bool exists;
            if (cancelled(io, error) || !io->installed(io->context, parent, &size, &exists, error))
                return false;
            if (!exists)
                space->overhead += space->block;
        }
        *separator = '/';
    }
    strcpy(previous, path);
    return true;
}

static bool estimate_targets(const struct preview_io *io, struct preview *preview, struct problem *error)
{
    struct estimate *space = &preview->space;
    size_t count = 0;
    for (size_t i = 0; i < ACTION_COUNT; ++i)
        count += space->operations[i];
    if (!count)
        return true;
    const struct operation **operations = malloc(count * sizeof(*operations));
    if (!operations)
        return problem(error, "Out of memory counting affected paths.");
    size_t entry = 0;
    for (size_t i = 0; i < preview->count; ++i)
        for (size_t j = 0; j < preview->updates[i].operation_count; ++j)
            operations[entry++] = &preview->updates[i].operations[j];
    qsort(operations, count, sizeof(*operations), compare_operations);

    char installed_parents[PATH_CAP] = "", backup_parents[PATH_CAP] = "";
    bool ok = true;
    for (size_t i = 0; i < count; ) {
        const char *path = operations[i]->path;
        uint32_t largest = 0, current;
        bool exists, write = false;
        do {
            const struct operation *op = operations[i++];
            write |= op->action != REMOVE_FILE;
            if (!op->directory && op->action != REMOVE_FILE && op->file.size > largest)
                largest = op->file.size;
        } while (i < count && !path_order(path, operations[i]->path));
        if (cancelled(io, error) || !io->installed(io->context, path, &current, &exists, error) ||
            (write && !estimate_parents(io, path, installed_parents, space, false, error))) {
            ok = false;
            break;
        }
        ++space->unique;
        if (exists) {
            ++space->existing;
            space->backup += allocated_data(current, space->block) + space->block;
            estimate_parents(io, path, backup_parents, space, true, error);
            if (preview->relaunch && !path_order(path, "System/BCWBUpdate"))
                space->updater_reserve = allocated_data(current, space->block) + 2 * space->block;
        }
        if (largest > current)
            space->growth += allocated_data(largest, space->block) - allocated_data(current, space->block);
        /* Reserve metadata and working-list space for the path. */
        space->overhead += 2 * space->block;
    }
    free(operations);
    return ok;
}

static bool choose_steps(const struct manifest *index, const char *version,
                         size_t *first, size_t *count, struct problem *error)
{
    *first = 0;
    *count = 0;
    if (!index->pack) {
        if (strcmp(index->from, version))
            return problem(error, "Update %s to %s requires BCWB %s. This system has %s.",
                           index->from, index->to, index->from, version);
        *count = 1;
        return true;
    }
    while (*first < index->step_count && strcmp(index->steps[*first].from, version))
        ++*first;
    if (*first == index->step_count) {
        if (!strcmp(index->to, version))
            return problem(error, "This system is already at Service Pack target %s.", index->to);
        return problem(error, "Service Pack %s to %s has no step starting at installed BCWB %s.",
                       index->from, index->to, version);
    }
    for (size_t i = *first; i < index->step_count; ++i) {
        ++*count;
        if (index->steps[i].updater)
            break;
    }
    return true;
}

static bool allocate_updates(struct preview *result, size_t count, struct problem *error)
{
    result->updates = calloc(count, sizeof(*result->updates));
    if (!result->updates)
        return problem(error, "Out of memory creating the update queue.");
    result->count = count;
    return true;
}

static bool verify_indexed(const struct step *steps, size_t count, const struct preview_io *io,
                           struct preview *result, struct problem *error)
{
    uint64_t block = result->space.block;
    if (!allocate_updates(result, count, error))
        return false;
    for (size_t i = 0; i < count; ++i) {
        const struct step *step = &steps[i];
        struct manifest *update = &result->updates[i];
        result->space.nested += step->archive.size;
        result->space.overhead += allocated_data(step->archive.size, block) - step->archive.size + block;
        if (cancelled(io, error) ||
            !io->verify(io->context, false, step->member, &step->archive, true, error) ||
            !read_manifest(io, true, update, error))
            return false;
        if (update->pack || strcmp(step->from, update->from) || strcmp(step->to, update->to) ||
            step->updater != update->updater)
            return problem(error, "Update %s does not match the selected release index.", step->member);
        if (!verify_update(io, update, true, &result->space, error))
            return false;
        result->relaunch = update->updater;
    }
    return estimate_targets(io, result, error);
}

bool build_indexed_preview(const struct step *steps, size_t count, uint64_t available, uint64_t block,
                           const struct preview_io *io, struct preview *result, struct problem *error)
{
    memset(result, 0, sizeof(*result));
    if (!count || !block)
        return problem(error, "No selected updates or invalid disk information.");
    result->space = (struct estimate){.available = available, .block = block, .overhead = WORK_BLOCKS * block};
    if (verify_indexed(steps, count, io, result, error))
        return true;
    free_preview(result);
    return false;
}

bool build_preview(const char *version, uint32_t archive, uint64_t available, uint64_t block,
                   const struct preview_io *io, struct preview *result, struct problem *error)
{
    memset(result, 0, sizeof(*result));
    if (!valid_version(version) || !block)
        return problem(error, "Invalid installed version or disk information.");
    result->space = (struct estimate){.archive = archive, .available = available, .block = block,
                                     .overhead = WORK_BLOCKS * block + allocated_data(archive, block) - archive};
    size_t first, count;
    if (cancelled(io, error) || !read_manifest(io, false, &result->index, error) ||
        !choose_steps(&result->index, version, &first, &count, error))
        goto failed;
    if (result->index.pack) {
        if (verify_indexed(result->index.steps + first, count, io, result, error))
            return true;
        goto failed;
    }
    if (!allocate_updates(result, 1, error))
        goto failed;
    result->updates[0] = result->index;
    memset(&result->index, 0, sizeof(result->index));
    result->relaunch = result->updates[0].updater;
    if (!verify_update(io, &result->updates[0], false, &result->space, error) ||
        !estimate_targets(io, result, error))
        goto failed;
    return true;

failed:
    free_preview(result);
    return false;
}

uint64_t required_space(const struct estimate *space, bool backup)
{
    return space->archive + space->nested + space->extracted + space->growth +
           space->overhead + space->updater_reserve + (backup ? space->backup : 0);
}

void free_preview(struct preview *preview)
{
    for (size_t i = 0; i < preview->count; ++i)
        free_manifest(&preview->updates[i]);
    free(preview->updates);
    free_manifest(&preview->index);
    memset(preview, 0, sizeof(*preview));
}
