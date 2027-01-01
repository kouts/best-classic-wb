#ifndef BCWB_UI_TEXT_H
#define BCWB_UI_TEXT_H

#include "preview.h"

const char *action_name(enum action action);
void wrap_text(char *result, size_t capacity, const char *text, size_t columns);

#endif
