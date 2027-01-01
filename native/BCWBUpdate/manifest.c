#include "preview.h"
#include "online.h"

#define JSMN_STATIC
#define JSMN_STRICT
#define JSMN_PARENT_LINKS
#include "vendor/jsmn/jsmn.h"

#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define COUNT(array) (sizeof(array) / sizeof((array)[0]))

bool problem(struct problem *error, const char *format, ...)
{
    va_list args;
    va_start(args, format);
    vsnprintf(error->text, sizeof(error->text), format, args);
    va_end(args);
    return false;
}

bool valid_version(const char *text)
{
    for (unsigned part = 0; part < 3; ++part) {
        unsigned length = 0;
        if (*text == '0' && text[1] >= '0' && text[1] <= '9')
            return false;
        while (*text >= '0' && *text <= '9') {
            ++text;
            ++length;
        }
        if (!length || length > 9 || *text != (part == 2 ? '\0' : '.'))
            return false;
        if (part < 2)
            ++text;
    }
    return true;
}

bool installed_version(char version[VERSION_CAP], char *data, size_t length)
{
    if (length < 2 || length > VERSION_CAP || data[length - 1] != '\n' ||
        memchr(data, '\0', length))
        return false;
    data[length - 1] = '\0';
    if (!valid_version(data))
        return false;
    strcpy(version, data);
    return true;
}

int version_order(const char *left, const char *right)
{
    for (unsigned i = 0; i < 3; ++i) {
        char *end_left, *end_right;
        unsigned long a = strtoul(left, &end_left, 10), b = strtoul(right, &end_right, 10);
        if (a != b)
            return a < b ? -1 : 1;
        left = end_left + 1;
        right = end_right + 1;
    }
    return 0;
}

static unsigned fold(unsigned character)
{
    if ((character >= 'A' && character <= 'Z') ||
        (character >= 0xc0 && character <= 0xde && character != 0xd7))
        return character + 32;
    return character;
}

int path_order(const char *left, const char *right)
{
    while (*left && fold((unsigned char)*left) == fold((unsigned char)*right)) {
        ++left;
        ++right;
    }
    return (int)fold((unsigned char)*left) - (int)fold((unsigned char)*right);
}

bool valid_path(const char *path)
{
    static const char *const reserved[] = {
        "s/bcwb-version", "system/bcwbupdate.state", "temp/bcwbupdate",
        "temp/bcwbupdate.log", "backups/bcwbupdate", "backups/bcwbupdate-new",
        "backups/bcwbupdate-old"
    };
    if (!*path || strlen(path) >= PATH_CAP)
        return false;
    const char *component = path;
    for (const char *p = path; ; ++p) {
        unsigned ch = (unsigned char)*p;
        if (ch == '/' || ch == 0) {
            size_t length = p - component;
            if (!length || length > 107 || (length == 1 && component[0] == '.') ||
                (length == 2 && component[0] == '.' && component[1] == '.'))
                return false;
            if (!ch)
                break;
            component = p + 1;
        } else if (ch < 32 || (ch >= 127 && ch < 160) || strchr(":\\*\"?", ch)) {
            return false;
        }
    }
    for (unsigned i = 0; i < COUNT(reserved); ++i) {
        const char *a = path, *b = reserved[i];
        while (*a && *b && fold((unsigned char)*a) == (unsigned char)*b) {
            ++a;
            ++b;
        }
        if (!*b && (!*a || *a == '.' || *a == '/'))
            return false;
    }
    return true;
}

struct json {
    const char *text;
    jsmntok_t *tokens;
    int count;
};

static int next(const struct json *json, int token)
{
    int end = json->tokens[token].end;
    while (++token < json->count && json->tokens[token].start < end)
        ;
    return token;
}

static unsigned hex_digit(unsigned c)
{
    if (c >= '0' && c <= '9')
        return c - '0';
    c = fold(c);
    return c >= 'a' && c <= 'f' ? c - 'a' + 10 : 16;
}

static unsigned unicode_word(const char **cursor)
{
    unsigned value = 0;
    for (unsigned n = 0; n < 4; ++n)
        value = (value << 4) + hex_digit((unsigned char)*(*cursor)++);
    return value;
}

/* The producer uses ASCII JSON. Keep file names Latin-1 and substitute only in display text. */
static bool string(const struct json *json, int token, char *out, size_t capacity, bool display)
{
    if (token < 0 || json->tokens[token].type != JSMN_STRING)
        return false;
    const char *in = json->text + json->tokens[token].start;
    const char *end = json->text + json->tokens[token].end;
    while (in < end) {
        unsigned ch = (unsigned char)*in++;
        if (ch == '\\') {
            ch = (unsigned char)*in++;
            switch (ch) {
            case 'b': ch = '\b'; break;
            case 'f': ch = '\f'; break;
            case 'n': ch = '\n'; break;
            case 'r': ch = '\r'; break;
            case 't': ch = '\t'; break;
            case 'u':
                ch = unicode_word(&in);
                if (ch >= 0xd800 && ch <= 0xdbff) {
                    if (end - in < 6 || in[0] != '\\' || in[1] != 'u')
                        return false;
                    in += 2;
                    unsigned low = unicode_word(&in);
                    if (low < 0xdc00 || low > 0xdfff)
                        return false;
                    ch = 0x10000;
                } else if (ch >= 0xdc00 && ch <= 0xdfff) {
                    return false;
                }
                break;
            }
        }
        if (!ch || capacity <= 1 || (ch > 255 && !display))
            return false;
        if (display && (ch > 255 || (ch >= 127 && ch < 160) ||
                        (ch < 32 && ch != '\n' && ch != '\r' && ch != '\t')))
            ch = '?';
        *out++ = (char)ch;
        --capacity;
    }
    *out = '\0';
    return true;
}

static char *allocated_string(const struct json *json, int token, bool display)
{
    if (token < 0 || json->tokens[token].type != JSMN_STRING)
        return NULL;
    size_t length = json->tokens[token].end - json->tokens[token].start + 1;
    char *buffer = malloc(length);
    if (buffer && !string(json, token, buffer, length, display)) {
        free(buffer);
        buffer = NULL;
    }
    return buffer;
}

static bool fields(const struct json *json, int token, const char *const *names,
                   size_t count, unsigned required, int *values)
{
    if (token < 0 || json->tokens[token].type != JSMN_OBJECT)
        return false;
    for (size_t i = 0; i < count; ++i)
        values[i] = -1;
    unsigned seen = 0;
    int end = next(json, token);
    for (int i = token + 1; i < end; ) {
        char key[24];
        if (i + 1 == end || !string(json, i, key, sizeof(key), false))
            return false;
        size_t field = 0;
        while (field < count && strcmp(names[field], key))
            ++field;
        if (field == count || (seen & (1u << field)))
            return false;
        seen |= 1u << field;
        values[field] = i + 1;
        i = next(json, i + 1);
    }
    return (seen & required) == required;
}

static bool integer(const struct json *json, int token, uint32_t limit, uint32_t *number)
{
    if (token < 0 || json->tokens[token].type != JSMN_PRIMITIVE)
        return false;
    int start = json->tokens[token].start;
    int end = json->tokens[token].end;
    if (start >= end || (end - start > 1 && json->text[start] == '0'))
        return false;
    uint32_t value = 0;
    for (int i = start; i < end; ++i) {
        unsigned digit = (unsigned char)json->text[i] - '0';
        if (digit > 9 || digit > limit || value > (limit - digit) / 10)
            return false;
        value = value * 10 + digit;
    }
    if (value > limit)
        return false;
    *number = value;
    return true;
}

static bool boolean(const struct json *json, int token, bool *value)
{
    if (token < 0 || json->tokens[token].type != JSMN_PRIMITIVE)
        return false;
    const char *p = json->text + json->tokens[token].start;
    int length = json->tokens[token].end - json->tokens[token].start;
    if (length == 4 && !memcmp(p, "true", 4))
        *value = true;
    else if (length == 5 && !memcmp(p, "false", 5))
        *value = false;
    else
        return false;
    return true;
}

static bool range(const struct json *json, int from, int to, char *left, char *right)
{
    return string(json, from, left, VERSION_CAP, false) && valid_version(left) &&
           string(json, to, right, VERSION_CAP, false) && valid_version(right) &&
           version_order(left, right) < 0;
}

static bool identity(const struct json *json, int size, int digest, struct identity *out)
{
    char text[65];
    if (!integer(json, size, MEMBER_LIMIT, &out->size) ||
        !string(json, digest, text, sizeof(text), false) || strlen(text) != 64)
        return false;
    for (unsigned i = 0; i < 32; ++i) {
        unsigned high = hex_digit((unsigned char)text[i * 2]);
        unsigned low = hex_digit((unsigned char)text[i * 2 + 1]);
        if (high > 15 || low > 15 || (text[i * 2] >= 'A' && text[i * 2] <= 'F') ||
            (text[i * 2 + 1] >= 'A' && text[i * 2 + 1] <= 'F'))
            return false;
        out->digest[i] = (uint8_t)((high << 4) | low);
    }
    return true;
}

static bool operation(const struct json *json, int token, struct operation *out)
{
    enum { PATH, TYPE, PROTECTION, COMMENT, ACTION, BYTES, SHA, AFTER };
    static const char *const names[] = {
        "path", "type", "protection", "comment", "action", "bytes", "sha256", "after_drawer"
    };
    int f[COUNT(names)];
    char type[12], action[12];
    uint32_t mask;
    if (!fields(json, token, names, COUNT(names), (1u << BYTES) - 1, f) ||
        !integer(json, f[PROTECTION], 65535, &mask) ||
        !string(json, f[TYPE], type, sizeof(type), false) ||
        !string(json, f[ACTION], action, sizeof(action), false))
        return false;
    out->protection = mask;
    out->directory = !strcmp(type, "directory");
    if (!out->directory && strcmp(type, "file"))
        return false;
    if (!strcmp(action, "add"))
        out->action = ADD_FILE;
    else if (!strcmp(action, "replace"))
        out->action = REPLACE_FILE;
    else if (!strcmp(action, "remove"))
        out->action = REMOVE_FILE;
    else
        return false;
    if (out->directory ? (f[BYTES] >= 0 || f[SHA] >= 0) : !identity(json, f[BYTES], f[SHA], &out->file))
        return false;
    out->path = allocated_string(json, f[PATH], false);
    out->comment = allocated_string(json, f[COMMENT], false);
    if (!out->path || !valid_path(out->path) || !out->comment || strlen(out->comment) > 79)
        return false;
    if (f[AFTER] >= 0) {
        out->after_drawer = allocated_string(json, f[AFTER], false);
        if (out->directory || out->action != REMOVE_FILE || !out->after_drawer || !valid_path(out->after_drawer))
            return false;
    }
    return true;
}

struct operation_key {
    const char *path;
    bool removed;
    size_t index;
};

static int compare_keys(const void *left, const void *right)
{
    const struct operation_key *a = left, *b = right;
    int comparison = path_order(a->path, b->path);
    return comparison ? comparison : (int)b->removed - (int)a->removed;
}

static const struct operation_key *find_operation(const struct manifest *out, const struct operation_key *ordered,
                                                  const char *path, bool removed)
{
    struct operation_key key = {path, removed, 0};
    return bsearch(&key, ordered, out->operation_count, sizeof(*ordered), compare_keys);
}

static bool check_operation(const struct manifest *out, const struct operation_key *ordered, size_t index,
                            struct problem *error)
{
    const struct operation *op = &out->operations[index];
    bool removed = op->action == REMOVE_FILE;
    char name[PATH_CAP];
    strcpy(name, op->path);
    for (char *separator = strchr(name, '/'); separator; separator = strchr(separator + 1, '/')) {
        *separator = '\0';
        const struct operation_key *parent = find_operation(out, ordered, name, removed);
        *separator = '/';
        if (parent) {
            const struct operation *drawer = &out->operations[parent->index];
            if (!drawer->directory ||
                (removed ? parent->index < index : (drawer->action == ADD_FILE && parent->index > index)))
                return problem(error, "Invalid parent drawer operation for %s.", op->path);
        }
    }

    size_t length = strlen(name);
    const struct operation_key *drawer = NULL;
    if (removed && !op->directory && length > 5 && !path_order(name + length - 5, ".info")) {
        name[length - 5] = '\0';
        drawer = find_operation(out, ordered, name, true);
    }
    if (drawer && out->operations[drawer->index].directory) {
        if (drawer->index >= index || !op->after_drawer ||
            strcmp(op->after_drawer, out->operations[drawer->index].path))
            return problem(error, "Drawer icon must follow its removed drawer: %s.", op->path);
    } else if (op->after_drawer) {
        return problem(error, "Missing retired drawer for %s.", op->path);
    }
    if (!op->directory && !removed &&
        (!path_order(op->path, "S") || !path_order(op->path, "System") ||
         !path_order(op->path, "Temp") || !path_order(op->path, "Backups")))
        return problem(error, "%s must remain a drawer.", op->path);
    return true;
}

static bool check_operations(struct manifest *out, const struct operation_key *ordered, struct problem *error)
{
    bool update = false, removes_updater = false;
    for (size_t i = 0; i < out->operation_count; ++i) {
        const struct operation *op = &out->operations[ordered[i].index];
        bool removed = ordered[i].removed;
        if (!path_order(op->path, "System/BCWBUpdate")) {
            if (!removed && op->directory)
                return problem(error, "System/BCWBUpdate must be a regular file.");
            removes_updater |= removed;
            update |= !removed && !op->directory;
        }
        if (i > 0 && !path_order(ordered[i - 1].path, op->path)) {
            const struct operation_key *before = &ordered[i - 1];
            if (before->removed == removed)
                return problem(error, "Repeated operation for %s.", op->path);
            if (op->action != ADD_FILE || before->index > ordered[i].index)
                return problem(error, "Removal must precede addition at %s.", op->path);
            struct operation *removal = &out->operations[before->index];
            removal->conversion = removal->directory != op->directory;
        }
    }
    if ((removes_updater && !update) || update != out->updater)
        return problem(error, "Invalid BCWBUpdate replacement or relaunch marker.");
    for (size_t i = 0; i < out->operation_count; ++i)
        if (!check_operation(out, ordered, i, error))
            return false;
    return true;
}

static bool operation_order(struct manifest *out, struct problem *error)
{
    if (!out->operation_count)
        return !out->updater || problem(error, "Invalid BCWBUpdate replacement or relaunch marker.");
    struct operation_key *ordered = malloc(out->operation_count * sizeof(*ordered));
    if (!ordered)
        return problem(error, "Out of memory checking update destinations.");
    for (size_t i = 0; i < out->operation_count; ++i) {
        const struct operation *op = &out->operations[i];
        ordered[i] = (struct operation_key){op->path, op->action == REMOVE_FILE, i};
    }
    qsort(ordered, out->operation_count, sizeof(*ordered), compare_keys);
    bool ok = check_operations(out, ordered, error);
    free(ordered);
    return ok;
}

static bool parse_update(const struct json *json, int ops, int hooks, struct manifest *out, struct problem *error)
{
    if (ops < 0 || hooks < 0 || json->tokens[ops].type != JSMN_ARRAY ||
        json->tokens[hooks].type != JSMN_ARRAY || json->tokens[hooks].size > 2)
        return problem(error, "Update requires an operation list and up to two hooks.");
    out->operation_count = json->tokens[ops].size;
    if (out->operation_count) {
        out->operations = calloc(out->operation_count, sizeof(*out->operations));
        if (!out->operations)
            return problem(error, "Out of memory reading update operations.");
    }
    int token = ops + 1;
    for (size_t i = 0; i < out->operation_count; ++i) {
        if (!operation(json, token, &out->operations[i]))
            return problem(error, "Invalid update operation %lu. Check its path, metadata and checksum.",
                           (unsigned long)i + 1);
        token = next(json, token);
    }
    static const char *const names[] = {"path", "bytes", "sha256"};
    token = hooks + 1;
    int previous = -1;
    out->hook_count = json->tokens[hooks].size;
    for (size_t i = 0; i < out->hook_count; ++i) {
        int f[COUNT(names)];
        char name[16];
        if (!fields(json, token, names, COUNT(names), 7, f) ||
            !string(json, f[0], name, sizeof(name), false) ||
            !identity(json, f[1], f[2], &out->hooks[i].file))
            return problem(error, "Invalid install hook record.");
        int index = !strcmp(name, "PreInstall") ? 0 : !strcmp(name, "PostInstall") ? 1 : -1;
        if (index <= previous)
            return problem(error, "Invalid or repeated install hook: %s.", name);
        previous = index;
        out->hooks[i].path = index == 0 ? "PreInstall" : "PostInstall";
        token = next(json, token);
    }
    return operation_order(out, error);
}

static bool parse_pack(const struct json *json, int list, struct manifest *out, struct problem *error)
{
    if (list < 0 || json->tokens[list].type != JSMN_ARRAY || !json->tokens[list].size)
        return problem(error, "Service Pack contains no update steps.");
    out->step_count = json->tokens[list].size;
    out->steps = calloc(out->step_count, sizeof(*out->steps));
    if (!out->steps)
        return problem(error, "Out of memory reading the Service Pack index.");
    static const char *const names[] = {"from", "to", "updater", "path", "bytes", "sha256"};
    const char *expected = out->from;
    int token = list + 1;
    for (size_t i = 0; i < out->step_count; ++i) {
        struct step *step = &out->steps[i];
        int f[COUNT(names)];
        char name[sizeof(step->member)];
        if (!fields(json, token, names, COUNT(names), 63, f) ||
            !range(json, f[0], f[1], step->from, step->to) ||
            !boolean(json, f[2], &step->updater) ||
            !string(json, f[3], name, sizeof(name), false) ||
            !identity(json, f[4], f[5], &step->archive))
            return problem(error, "Invalid Service Pack step %lu.", (unsigned long)i + 1);
        snprintf(step->member, sizeof(step->member), "Update-%s-to-%s.lha", step->from, step->to);
        if (strcmp(name, step->member))
            return problem(error, "Unexpected Service Pack member name. Expected %s.", step->member);
        if (strcmp(step->from, expected))
            return problem(error, "Service Pack has a version gap at %s.", expected);
        expected = step->to;
        token = next(json, token);
    }
    return !strcmp(expected, out->to) || problem(error, "Service Pack target does not match its last step.");
}

static bool open_json(const char *data, size_t length, struct json *json, struct problem *error)
{
    if (!length || length > MANIFEST_LIMIT)
        return problem(error, "JSON document is empty or exceeds 1 MiB.");
    for (size_t i = 0; i < length; ++i) {
        if (!data[i])
            return problem(error, "JSON document contains a raw NUL byte.");
        if ((unsigned char)data[i] > 127)
            return problem(error, "JSON document must use ASCII with escaped international characters.");
    }
    jsmn_parser parser;
    jsmn_init(&parser);
    int count = jsmn_parse(&parser, data, length, NULL, 0);
    if (count == JSMN_ERROR_PART)
        return problem(error, "Truncated JSON document.");
    if (count < 1)
        return problem(error, "Invalid JSON document.");
    if (count > 65536)
        return problem(error, "JSON document exceeds the token limit.");
    *json = (struct json){data, calloc((size_t)count, sizeof(*json->tokens)), count};
    if (!json->tokens)
        return problem(error, "Out of memory reading JSON.");
    jsmn_init(&parser);
    int parsed = jsmn_parse(&parser, data, length, json->tokens, (unsigned)count);
    if (parsed == count && parser.pos == length && next(json, 0) == count)
        return true;
    free(json->tokens);
    return problem(error, parsed == JSMN_ERROR_PART ? "Truncated JSON document." :
                                                    "Expected one complete JSON object.");
}

bool parse_manifest(const char *data, size_t length, struct manifest *out, struct problem *error)
{
    memset(out, 0, sizeof(*out));
    struct json json;
    if (!open_json(data, length, &json, error))
        return false;
    bool ok = false;
    enum { SCHEMA, KIND, FROM, TO, NOTES, UPDATER, OPERATIONS, HOOKS, NUMBER, STEPS };
    static const char *const names[] = {
        "schema", "kind", "from", "to", "notes", "updater", "operations", "hooks", "number", "steps"
    };
    int f[COUNT(names)];
    char kind[8];
    uint32_t number;
    if (!fields(&json, 0, names, COUNT(names), (1u << UPDATER) - 1, f) ||
               !integer(&json, f[SCHEMA], 1, &number) || number != 1 ||
               !string(&json, f[KIND], kind, sizeof(kind), false) ||
               !range(&json, f[FROM], f[TO], out->from, out->to)) {
        problem(error, "Invalid manifest JSON, schema, fields or release range.");
    } else if (!(out->notes = allocated_string(&json, f[NOTES], true))) {
        problem(error, "Invalid or unavailable release notes.");
    } else if (!strcmp(kind, "update") && f[NUMBER] < 0 && f[STEPS] < 0 &&
               boolean(&json, f[UPDATER], &out->updater)) {
        ok = parse_update(&json, f[OPERATIONS], f[HOOKS], out, error);
    } else if (!strcmp(kind, "pack") && f[UPDATER] < 0 && f[OPERATIONS] < 0 && f[HOOKS] < 0 &&
               integer(&json, f[NUMBER], MEMBER_LIMIT, &number) && number) {
        out->pack = true;
        ok = parse_pack(&json, f[STEPS], out, error);
    } else {
        problem(error, "Expected a schema 1 update or Service Pack manifest.");
    }
    free(json.tokens);
    if (!ok)
        free_manifest(out);
    return ok;
}

static char *catalogue_text(const struct json *json, int token)
{
    return allocated_string(json, token, true);
}

static bool catalogue_url_valid(const char *url)
{
    if (strncmp(url, "https://", 8))
        return false;
    for (const unsigned char *p = (const unsigned char *)url + 8; *p; ++p)
        if (*p <= 32 || *p >= 127 || strchr("\\\"<>#`", *p))
            return false;
    size_t authority = strcspn(url + 8, "/?");
    return authority && !memchr(url + 8, '@', authority);
}

static bool catalogue_step(const struct json *json, int token, struct catalogue_step *out)
{
    enum { FROM, TO, FRESH, NOTES, UPDATER, URL, BYTES, SHA };
    static const char *const names[] = {"from", "to", "fresh", "notes", "updater", "url", "bytes", "sha256"};
    int f[COUNT(names)];
    if (!fields(json, token, names, COUNT(names), (1u << UPDATER) - 1, f) ||
        !range(json, f[FROM], f[TO], out->step.from, out->step.to) ||
        !boolean(json, f[FRESH], &out->fresh) ||
        !(out->notes = catalogue_text(json, f[NOTES])))
        return false;
    if (out->fresh)
        return f[UPDATER] < 0 && f[URL] < 0 && f[BYTES] < 0 && f[SHA] < 0;
    return boolean(json, f[UPDATER], &out->step.updater) &&
           identity(json, f[BYTES], f[SHA], &out->step.archive) && out->step.archive.size > 0 &&
           (out->url = allocated_string(json, f[URL], false)) != NULL &&
           strlen(out->url) < URL_CAP && catalogue_url_valid(out->url);
}

bool parse_catalogue(const char *data, size_t length, struct catalogue *out, struct problem *error)
{
    memset(out, 0, sizeof(*out));
    struct json json;
    if (!open_json(data, length, &json, error))
        return false;
    enum { SCHEMA, BASELINE, LATEST, ENABLED, MESSAGE, PACK_NUMBER, STEPS };
    static const char *const names[] = {"schema", "baseline", "latest", "enabled", "message", "packNumber", "steps"};
    int f[COUNT(names)];
    uint32_t number;
    bool ok = fields(&json, 0, names, COUNT(names), (1u << COUNT(names)) - 1, f) &&
              integer(&json, f[SCHEMA], 1, &number) && number == 1 &&
              string(&json, f[BASELINE], out->baseline, VERSION_CAP, false) && valid_version(out->baseline) &&
              string(&json, f[LATEST], out->latest, VERSION_CAP, false) && valid_version(out->latest) &&
              version_order(out->baseline, out->latest) <= 0 &&
              boolean(&json, f[ENABLED], &out->enabled) &&
              (out->message = catalogue_text(&json, f[MESSAGE])) != NULL &&
              integer(&json, f[PACK_NUMBER], MEMBER_LIMIT, &number) && json.tokens[f[STEPS]].type == JSMN_ARRAY;
    if (!ok) {
        problem(error, "Invalid online catalogue fields or release range.");
    } else {
        out->count = json.tokens[f[STEPS]].size;
        if (out->count) {
            out->steps = calloc(out->count, sizeof(*out->steps));
            if (!out->steps)
                ok = problem(error, "Out of memory reading the online catalogue.");
        }
        int token = f[STEPS] + 1;
        for (size_t i = 0; ok && i < out->count; ++i) {
            if (!catalogue_step(&json, token, &out->steps[i]))
                ok = problem(error, "Invalid online catalogue step %lu. Check its fields and HTTPS URL.",
                             (unsigned long)i + 1);
            token = next(&json, token);
        }
    }
    free(json.tokens);
    if (!ok)
        free_catalogue(out);
    return ok;
}

void free_catalogue(struct catalogue *catalogue)
{
    if (catalogue->steps) {
        for (size_t i = 0; i < catalogue->count; ++i) {
            free(catalogue->steps[i].url);
            free(catalogue->steps[i].notes);
        }
    }
    free(catalogue->steps);
    free(catalogue->message);
    memset(catalogue, 0, sizeof(*catalogue));
}

void free_manifest(struct manifest *manifest)
{
    if (manifest->operations) {
        for (size_t i = 0; i < manifest->operation_count; ++i) {
            free(manifest->operations[i].path);
            free(manifest->operations[i].comment);
            free(manifest->operations[i].after_drawer);
        }
    }
    free(manifest->operations);
    free(manifest->steps);
    free(manifest->notes);
    memset(manifest, 0, sizeof(*manifest));
}
