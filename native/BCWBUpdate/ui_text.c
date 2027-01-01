#include "ui_text.h"

#include <string.h>

const char *action_name(enum action action)
{
    static const char *const names[] = {"Add", "Replace", "Remove"};
    return names[action];
}

static int breakpoint(char ch)
{
    return ch == ' ' || ch == '\t';
}

void wrap_text(char *result, size_t capacity, const char *text, size_t columns)
{
    size_t written = 0;
    if (!capacity)
        return;
    if (!columns) {
        *result = '\0';
        return;
    }
    while (*text && written + 1 < capacity) {
        const char *end = text + strcspn(text, "\r\n");
        while (text < end && written + 1 < capacity) {
            size_t remaining = (size_t)(end - text);
            size_t length = remaining <= columns ? remaining : columns;
            if (length < remaining && !breakpoint(text[length])) {
                size_t split = length;
                while (split && !breakpoint(text[split]))
                    --split;
                if (split)
                    length = split;
            }
            for (size_t i = 0; i < length && written + 1 < capacity; ++i)
                result[written++] = text[i] == '\t' ? ' ' : text[i];
            text += length;
            if (text < end) {
                while (text < end && breakpoint(*text))
                    ++text;
                if (text < end && written + 1 < capacity)
                    result[written++] = '\n';
            }
        }
        if (text < end || !*text || written + 1 == capacity)
            break;
        if (*text++ == '\r' && *text == '\n')
            ++text;
        result[written++] = '\n';
    }
    result[written] = '\0';
}
