#include "dependency_check.h"
#include "preview.h"
#include "self_replace.h"
#include "ui_text.h"

#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define ZERO_SHA "\"sha256\":\"0000000000000000000000000000000000000000000000000000000000000000\""
#define FILE_FIELDS "\"type\":\"file\",\"protection\":2,\"comment\":\"\",\"bytes\":12," ZERO_SHA
#define FILE_OP(action, path) "{\"action\":\"" action "\",\"path\":\"" path "\"," FILE_FIELDS "}"
#define DIR_OP(action, path) "{\"action\":\"" action "\",\"path\":\"" path \
    "\",\"type\":\"directory\",\"protection\":0,\"comment\":\"\"}"
#define UPDATE(from, to, updater, notes, ops) \
    "{\"schema\":1,\"kind\":\"update\",\"from\":\"" from "\",\"to\":\"" to \
    "\",\"updater\":" updater ",\"notes\":\"" notes "\",\"hooks\":[],\"operations\":[" ops "]}"
#define STEP(from, to, updater) \
    "{\"from\":\"" from "\",\"to\":\"" to "\",\"updater\":" updater \
    ",\"path\":\"Update-" from "-to-" to ".lha\",\"bytes\":100," ZERO_SHA "}"
#define PACK(first, second) \
    "{\"schema\":1,\"kind\":\"pack\",\"from\":\"90.0.0\",\"to\":\"90.0.2\",\"notes\":\"\"," \
    "\"number\":1,\"steps\":[" first "," second "]}"

static const char ab[] = UPDATE("90.0.0", "90.0.1", "false", "Caf\\u00e9",
    FILE_OP("add", "Tools/Caf\\u00e9") "," FILE_OP("replace", "Tools/Viewer"));
static const char bc[] = UPDATE("90.0.1", "90.0.2", "false", "Second update",
    FILE_OP("replace", "Tools/Viewer"));
static const char ac[] = PACK(STEP("90.0.0", "90.0.1", "false"), STEP("90.0.1", "90.0.2", "false"));
static const char stop[] = PACK(STEP("90.0.0", "90.0.1", "true"), STEP("90.0.1", "90.0.2", "false"));
static const char self[] = UPDATE("90.0.0", "90.0.1", "true", "",
    FILE_OP("replace", "System/BCWBUpdate"));
static const char deep[] = UPDATE("90.0.0", "90.0.1", "false", "",
    FILE_OP("add", "Tools/One/Two/Three/Four/Five/Editor") ","
    FILE_OP("add", "tools/one/two/three/four/five/Pilot"));

struct fixture {
    const char *outer, *first, *second;
    const char *active;
    size_t nested_calls, member_calls, stat_calls;
    bool cancel, checksum_failure;
    bool deep_parents, deep_files;
};

static char *get_example(void *context, bool nested, size_t *length, struct problem *error)
{
    const struct fixture *fixture = context;
    const char *source = nested ? fixture->active : fixture->outer;
    if (!source) {
        problem(error, "Attempted to open an unreadable nested archive.");
        return NULL;
    }
    *length = strlen(source);
    char *copy = malloc(*length);
    assert(copy);
    memcpy(copy, source, *length);
    return copy;
}

static bool verify_example(void *context, bool nested, const char *name, const struct identity *expected,
                           bool save, struct problem *error)
{
    struct fixture *fixture = context;
    if (save) {
        assert(!nested && expected->size == 100);
        ++fixture->nested_calls;
        if (!strcmp(name, "Update-90.0.0-to-90.0.1.lha"))
            fixture->active = fixture->first;
        else {
            assert(!strcmp(name, "Update-90.0.1-to-90.0.2.lha"));
            fixture->active = fixture->second;
        }
    } else {
        ++fixture->member_calls;
        assert(!strncmp(name, "Files/", 6));
        assert(expected->size == 12);
        if (fixture->checksum_failure)
            return problem(error, "SHA-256 mismatch for %s.", name);
    }
    return true;
}

static bool stat_example(void *context, const char *name, uint32_t *size, bool *exists,
                         struct problem *error)
{
    (void)error;
    struct fixture *fixture = context;
    ++fixture->stat_calls;
    if (fixture->outer == deep) {
        unsigned depth = 0;
        for (const char *p = name; *p; ++p)
            depth += *p == '/';
        *exists = depth == 6 ? fixture->deep_files : depth == 0 || fixture->deep_parents;
        *size = *exists && depth == 6 ? 5 : 0;
        return true;
    }
    *exists = strcmp(name, "Tools/Caf\xe9") != 0;
    *size = *exists ? 5 : 0;
    return true;
}

static bool cancelled_example(void *context)
{
    return ((struct fixture *)context)->cancel;
}

static bool check_queue(struct fixture *fixture, const char *version,
                        struct preview *preview, struct problem *error)
{
    const struct preview_io io = {fixture, get_example, verify_example, stat_example, cancelled_example};
    return build_preview(version, 280, 100000, 512, &io, preview, error);
}

static void check_queues(void)
{
    struct preview preview;
    struct problem error;
    struct fixture full = {.outer = ac, .first = ab, .second = bc};
    assert(check_queue(&full, "90.0.0", &preview, &error));
    assert(preview.count == 2 && !preview.relaunch && full.nested_calls == 2 && full.member_calls == 3);
    assert(preview.space.unique == 2 && preview.space.existing == 1 && full.stat_calls == 3);
    assert(preview.space.operations[ADD_FILE] == 1 && preview.space.operations[REPLACE_FILE] == 2);
    assert(preview.space.nested == 200 && preview.space.extracted == 24);
    assert(required_space(&preview.space, true) > required_space(&preview.space, false));
    assert(!strcmp(preview.updates[0].notes, "Caf\xe9"));
    free_preview(&preview);

    struct fixture middle = {.outer = ac, .second = bc};
    assert(check_queue(&middle, "90.0.1", &preview, &error));
    assert(preview.count == 1 && middle.nested_calls == 1 && middle.member_calls == 1);
    assert(!strcmp(preview.updates[0].from, "90.0.1"));
    free_preview(&preview);

    struct fixture stop_at_upgrade = {.outer = stop, .first = self};
    assert(check_queue(&stop_at_upgrade, "90.0.0", &preview, &error));
    assert(preview.count == 1 && preview.relaunch && stop_at_upgrade.nested_calls == 1);
    assert(!strcmp(preview.index.to, "90.0.2") && !strcmp(preview.updates[0].to, "90.0.1"));
    assert(preview.space.updater_reserve == 1536);
    uint64_t no_backup = required_space(&preview.space, false);
    preview.space.updater_reserve = 0;
    assert(no_backup == required_space(&preview.space, false) + 1536);
    free_preview(&preview);

    struct fixture standalone = {.outer = ab};
    assert(!check_queue(&standalone, "90.0.1", &preview, &error));
    assert(strstr(error.text, "requires BCWB 90.0.0") && !standalone.member_calls);
    standalone.checksum_failure = true;
    assert(!check_queue(&standalone, "90.0.0", &preview, &error));
    assert(strstr(error.text, "SHA-256 mismatch") && standalone.member_calls == 1);
    standalone.cancel = true;
    assert(!check_queue(&standalone, "90.0.0", &preview, &error));
    assert(strstr(error.text, "cancelled") && standalone.member_calls == 1);
}

static void check_nested_space(void)
{
    struct preview preview;
    struct problem error;
    struct fixture fixture = {.outer = deep};
    assert(check_queue(&fixture, "90.0.0", &preview, &error));
    assert(fixture.stat_calls == 8 && preview.space.unique == 2 && !preview.space.backup);
    uint64_t missing_parents = required_space(&preview.space, false);
    free_preview(&preview);

    fixture.deep_parents = true;
    assert(check_queue(&fixture, "90.0.0", &preview, &error));
    assert(missing_parents == required_space(&preview.space, false) + 5 * preview.space.block);
    free_preview(&preview);

    fixture.deep_files = true;
    assert(check_queue(&fixture, "90.0.0", &preview, &error));
    assert(preview.space.existing == 2);
    assert(preview.space.backup == (6 + 2 * 2) * preview.space.block);
    free_preview(&preview);
}

static void check_conversions(void)
{
    static const char conversions[] = UPDATE("90.0.0", "90.0.1", "false", "",
        FILE_OP("remove", "Tools/ToDrawer") "," DIR_OP("remove", "Tools/ToFile") ","
        FILE_OP("remove", "Tools/Same") "," FILE_OP("remove", "Tools/OnlyRemove") ","
        DIR_OP("add", "tools/todrawer") "," FILE_OP("add", "tools/tofile") "," FILE_OP("add", "Tools/Same"));
    struct manifest document;
    struct problem error;
    assert(parse_manifest(conversions, sizeof(conversions) - 1, &document, &error));
    assert(document.operations[0].conversion && document.operations[1].conversion);
    for (size_t i = 2; i < document.operation_count; ++i)
        assert(!document.operations[i].conversion);
    free_manifest(&document);
}

static void check_manifest_rules(void)
{
    static const char *const invalid[] = {
        UPDATE("90.0.0", "90.0.1", "false", "", FILE_OP("add", "Tools/../C/File")),
        UPDATE("90.0.0", "90.0.1", "false", "", FILE_OP("add", "RAM:File")),
        UPDATE("90.0.0", "90.0.1", "false", "", FILE_OP("add", "S/BCWB-Version.new")),
        UPDATE("90.0.0", "90.0.1", "false", "", FILE_OP("add", "s")),
        UPDATE("90.0.0", "90.0.1", "false", "", FILE_OP("replace", "System")),
        UPDATE("90.0.0", "90.0.1", "false", "", FILE_OP("replace", "Temp")),
        UPDATE("90.0.0", "90.0.1", "false", "", FILE_OP("replace", "Backups")),
        UPDATE("90.0.0", "90.0.1", "false", "", FILE_OP("remove", "System/BCWBUpdate")),
        UPDATE("90.0.0", "90.0.1", "false", "", DIR_OP("replace", "System/BCWBUpdate")),
        UPDATE("90.0.0", "90.0.1", "false", "", DIR_OP("add", "system/bcwbupdate")),
        UPDATE("90.0.0", "90.0.1", "false", "",
               FILE_OP("replace", "Tools/Parent") "," FILE_OP("add", "tools/parent/Child")),
        UPDATE("90.0.0", "90.0.1", "false", "",
               FILE_OP("replace", "Tools/Viewer") "," FILE_OP("add", "tools/viewer")),
        UPDATE("90.0.0", "90.0.1", "false", "\\u0000", ""),
        PACK(STEP("90.0.0", "90.0.1", "false"), STEP("90.0.3", "90.0.4", "false"))
    };
    struct manifest document;
    struct problem error;
    for (size_t i = 0; i < sizeof(invalid) / sizeof(*invalid); ++i)
        assert(!parse_manifest(invalid[i], strlen(invalid[i]), &document, &error));
    char version[VERSION_CAP];
    char valid[] = "90.0.0\n";
    char extra[] = "90.0.0\n90.0.1\n";
    char leading[] = "090.0.0\n";
    assert(installed_version(version, valid, sizeof(valid) - 1) && !strcmp(version, "90.0.0"));
    assert(!installed_version(version, leading, sizeof(leading) - 1));
    assert(!installed_version(version, extra, sizeof(extra) - 1));
    assert(version_order("99.9.9", "100.0.0") < 0);
}

static void check_json_boundaries(void)
{
    static const char trailing_root[] = UPDATE("90.0.0", "90.0.1", "false", "", "") "\n{}";
    static const char trailing_number[] = UPDATE("90.0.0", "90.0.1", "false", "", "") " 0";
    static const char raw_nul[] = UPDATE("90.0.0", "90.0.1", "false", "before\0after", "");
    static const char trailing_nul[] = UPDATE("90.0.0", "90.0.1", "false", "", "") "\0{}";
    static const char whitespace[] = UPDATE("90.0.0", "90.0.1", "false", "", "") " \t\r\n";
    static const char truncated_string[] = "{\"schema\":1,\"kind\":\"up";
    static const char leading_zero[] = UPDATE("90.0.0", "90.0.1", "false", "",
        "{\"action\":\"add\",\"path\":\"Tools/Test\",\"type\":\"file\","
        "\"comment\":\"\",\"protection\":02,\"bytes\":12," ZERO_SHA "}");
    struct manifest document;
    struct problem error;
    assert(!parse_manifest(trailing_root, sizeof(trailing_root) - 1, &document, &error));
    assert(!parse_manifest(trailing_number, sizeof(trailing_number) - 1, &document, &error));
    assert(!parse_manifest(raw_nul, sizeof(raw_nul) - 1, &document, &error) && strstr(error.text, "NUL"));
    assert(!parse_manifest(trailing_nul, sizeof(trailing_nul) - 1, &document, &error));
    assert(!parse_manifest(truncated_string, sizeof(truncated_string) - 1, &document, &error) &&
           strstr(error.text, "Truncated"));
    assert(!parse_manifest(ab, sizeof(ab) - 2, &document, &error) && strstr(error.text, "Truncated"));
    assert(!parse_manifest(leading_zero, sizeof(leading_zero) - 1, &document, &error));
    assert(parse_manifest(whitespace, sizeof(whitespace) - 1, &document, &error));
    free_manifest(&document);
}

static void check_request_wrapping(void)
{
    char line[128];
    assert(!strcmp(action_name(ADD_FILE), "Add"));
    assert(!strcmp(action_name(REPLACE_FILE), "Replace"));
    assert(!strcmp(action_name(REMOVE_FILE), "Remove"));
    wrap_text(line, sizeof(line), "Close the program. Try again.\r\n\r\nSYS:ABCDEF/LongPath", 12);
    assert(!strcmp(line, "Close the\nprogram. Try\nagain.\n\nSYS:ABCDEF/L\nongPath"));
    wrap_text(line, 5, "123456789", 3);
    assert(!strcmp(line, "123\n"));
}

struct promotion_fixture {
    struct promotion state;
    char events[24];
    size_t count;
    unsigned failed_event;
    bool restore_fails, checkpointed;
    unsigned live_mask, saved_mask;
};

static bool event(struct promotion_fixture *fixture, char kind, struct problem *error)
{
    assert(fixture->count + 1 < sizeof(fixture->events));
    fixture->events[fixture->count++] = kind;
    fixture->events[fixture->count] = '\0';
    return fixture->count != fixture->failed_event || problem(error, "Injected failure at %c.", kind);
}

static bool save_example(void *context, struct problem *error)
{
    struct promotion_fixture *fixture = context;
    assert(fixture->state.live == LIVE_ORIGINAL && !fixture->state.saved);
    if (!event(fixture, 'S', error))
        return false;
    fixture->state.saved = true;
    fixture->saved_mask = fixture->live_mask;
    return true;
}

static bool checkpoint_example(void *context, struct problem *error)
{
    struct promotion_fixture *fixture = context;
    assert(fixture->state.saved);
    if (!event(fixture, 'F', error))
        return false;
    fixture->checkpointed = true;
    return true;
}

static bool retire_example(void *context, bool duplicate, struct problem *error)
{
    struct promotion_fixture *fixture = context;
    assert(fixture->checkpointed && fixture->state.saved && fixture->state.live == LIVE_ORIGINAL);
    assert(duplicate == fixture->state.displaced);
    if (!event(fixture, duplicate ? 'D' : 'R', error))
        return false;
    fixture->state.live = LIVE_MISSING;
    fixture->state.displaced = true;
    return true;
}

static bool install_example(void *context, struct problem *error)
{
    struct promotion_fixture *fixture = context;
    assert(fixture->checkpointed && fixture->state.saved && fixture->state.live == LIVE_MISSING);
    if (!event(fixture, 'I', error))
        return false;
    fixture->state.live = LIVE_REPLACEMENT;
    fixture->live_mask = 0x1020;
    return true;
}

static bool restore_example(void *context, struct problem *error)
{
    struct promotion_fixture *fixture = context;
    assert(fixture->state.saved);
    if (!event(fixture, 'B', error) || fixture->restore_fails)
        return problem(error, "Injected rollback failure.");
    if (fixture->state.live == LIVE_MISSING) {
        fixture->state.live = LIVE_ORIGINAL;
        fixture->state.displaced = false;
        fixture->live_mask = fixture->saved_mask;
    }
    return true;
}

static bool promote_example(struct promotion_fixture *fixture, struct problem *error)
{
    struct promotion_io io = {
        fixture, save_example, retire_example, install_example, restore_example, checkpoint_example
    };
    return promote_updater(fixture->state, &io, error);
}

static void check_promotions(void)
{
    struct problem error = {0};
    /* A metadata-only release or a customised executable can already match the incoming bytes. */
    const struct promotion identical = {classify_updater(true, false, false, false, true), false, false};
    struct promotion_fixture same = {.state = identical, .live_mask = 0x1004};
    assert(same.state.live == LIVE_ORIGINAL && promote_example(&same, &error));
    assert(!strcmp(same.events, "SFRFIF"));
    assert(same.state.live == LIVE_REPLACEMENT && same.saved_mask == 0x1004 && same.live_mask == 0x1020);
    assert(classify_updater(true, true, true, true, true) == LIVE_REPLACEMENT);
    same.count = 0;
    assert(promote_example(&same, &error) && !strcmp(same.events, "F"));

    for (unsigned fail = 1; fail <= 6; ++fail) {
        struct promotion_fixture fixture = {.state = identical, .live_mask = 4, .failed_event = fail};
        assert(!promote_example(&fixture, &error));
        if (fail == 6)
            assert(fixture.state.live == LIVE_REPLACEMENT && fixture.state.saved && fixture.state.displaced);
        else
            assert(fixture.state.live == LIVE_ORIGINAL && fixture.live_mask == 4);
    }

    struct promotion_fixture gap = {.state = identical, .live_mask = 4, .failed_event = 5, .restore_fails = true};
    assert(!promote_example(&gap, &error));
    assert(gap.state.live == LIVE_MISSING && gap.state.saved && gap.state.displaced &&
           strstr(error.text, UPDATER_FALLBACK));
    gap.count = 0;
    gap.failed_event = 0;
    assert(promote_example(&gap, &error) && !strcmp(gap.events, "FIF"));

    struct promotion_fixture rescued = {
        .state = {classify_updater(true, true, true, true, false), true, true}, .saved_mask = 4, .live_mask = 4
    };
    assert(promote_example(&rescued, &error) && !strcmp(rescued.events, "FDFIF"));
    assert(classify_updater(true, true, true, false, false) == LIVE_UNEXPECTED);
    struct promotion_fixture conflicting = {.state = {LIVE_UNEXPECTED, true, true}};
    assert(!promote_example(&conflicting, &error) && !conflicting.count);
}

int main(void)
{
    assert(allocated_data(0, 512) == 0);
    assert(allocated_data(72 * 512, 512) == 72 * 512);
    assert(allocated_data(72 * 512 + 1, 512) == 74 * 512);
    assert(allocated_data(144 * 512 + 1, 512) == 147 * 512);
    assert(allocated_data(145 * 1024, 1024) == 145 * 1024);
    const char *failure = dependency_check();
    if (failure) {
        fprintf(stderr, "%s\n", failure);
        return EXIT_FAILURE;
    }

    check_manifest_rules();
    check_json_boundaries();
    check_queues();
    check_nested_space();
    check_conversions();
    check_request_wrapping();
    check_promotions();
    puts("Manifest, queue, space, cancel, SHA-256 and updater promotion checks passed.");
    return EXIT_SUCCESS;
}
