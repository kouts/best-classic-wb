#include "apply_dos.h"
#include "ui_text.h"

#include <classes/window.h>
#include <clib/alib_protos.h>
#include <dos/dos.h>
#include <gadgets/button.h>
#include <gadgets/checkbox.h>
#include <gadgets/fuelgauge.h>
#include <gadgets/layout.h>
#include <gadgets/listbrowser.h>
#include <libraries/asl.h>
#include <proto/asl.h>
#include <proto/button.h>
#include <proto/checkbox.h>
#include <proto/dos.h>
#include <proto/exec.h>
#include <proto/fuelgauge.h>
#include <proto/intuition.h>
#include <proto/layout.h>
#include <proto/listbrowser.h>
#include <proto/wb.h>
#include <proto/window.h>
#include <reaction/reaction_macros.h>

#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* Libnix starts both Shell and Workbench launches. Use GameRunWB's stack size. */
ULONG __stack = 32768;
struct IntuitionBase *IntuitionBase;
struct Library *WindowBase, *LayoutBase, *ButtonBase, *CheckBoxBase, *ListBrowserBase, *AslBase, *FuelGaugeBase;
struct Library *WorkbenchBase;

enum control { OPEN = 1, ONLINE, DETAILS, NOTES, BACKUP, CANCEL, INSTALL, HELP, CONTROL_COUNT };
enum page { SUMMARY, FILES, RELEASE_NOTES };

#define HELP_PATH "SYS:Locale/Help/BCWBUpdate.guide"
#define HELP_VIEWER "SYS:Utilities/MultiView"

struct view {
    Object *object, *list, *gauge, *controls[CONTROL_COUNT], *owned[16];
    unsigned owned_count;
    struct Window *window;
    struct List rows;
    ULONG signals;
    struct preview preview;
    struct recovery recovery;
    struct catalogue catalogue;
    struct online_route route;
    struct download_size downloads;
    char version[VERSION_CAP];
    char last_path[PATH_CAP];
    char source[PATH_CAP];
    char stage[2 * VERSION_CAP + 80];
    const char *report;
    enum page page;
    bool ready, backup_enabled, closing, cli, installing, blocked;
    bool online, checking, network_cancel, download_size_known;
};

static LONG ask(struct Window *window, const char *text, const char *choices)
{
    char wrapped[2 * sizeof(((struct problem *)0)->text)];
    wrap_text(wrapped, sizeof(wrapped), text, 56);
    struct EasyStruct box = {
        sizeof(box), 0, (CONST_STRPTR)"BCWBUpdate", (CONST_STRPTR)"%s", (CONST_STRPTR)choices
    };
    ULONG arguments[] = {(ULONG)wrapped};
    LONG choice = EasyRequestArgs(window, &box, NULL, arguments);
    return choice > 0 ? choice : 0;
}

static void requester(struct Window *window, const char *text)
{
    ask(window, text, "OK");
}

static void open_help(struct Window *window)
{
    BPTR guide = Open(HELP_PATH, MODE_OLDFILE);
    if (!guide) {
        requester(window, "The BCWBUpdate guide is missing or unreadable. Check for " HELP_PATH ".");
        return;
    }
    Close(guide);

    BPTR viewer = Open(HELP_VIEWER, MODE_OLDFILE);
    if (!viewer) {
        requester(window, "MultiView is needed to show the guide. Check for " HELP_VIEWER ".");
        return;
    }
    Close(viewer);

    WorkbenchBase = OpenLibrary("workbench.library", 44);
    bool opened = WorkbenchBase && OpenWorkbenchObjectA(HELP_PATH, NULL);
    if (WorkbenchBase) {
        CloseLibrary(WorkbenchBase);
        WorkbenchBase = NULL;
    }
    if (!opened)
        requester(window, "Workbench could not open the guide. Check that Workbench is running and "
                          "the guide has its Project icon.");
}

static bool claim_instance(struct SignalSemaphore *semaphore)
{
    static char name[] = "BCWBUpdate.Operation";
    InitSemaphore(semaphore);
    semaphore->ss_Link.ln_Name = name;
    Forbid();
    bool available = FindSemaphore(name) == NULL;
    if (available)
        AddSemaphore(semaphore);
    Permit();
    return available;
}

static Object *own(struct view *view, Object *item)
{
    if (item)
        view->owned[view->owned_count++] = item;
    return item;
}

static Object *button(struct view *view, enum control id, const char *title)
{
    view->controls[id] = own(view, NewObject(BUTTON_GetClass(), NULL, GA_ID, id, GA_Text, title,
                                           GA_RelVerify, TRUE, TAG_DONE));
    return view->controls[id];
}

static Object *button_row(struct view *view, Object *a, Object *b, Object *c, Object *d, bool compact_last)
{
    if (!a || !b || !c || !d)
        return NULL;
    return own(view, NewObject(LAYOUT_GetClass(), NULL, LAYOUT_Orientation, LAYOUT_ORIENT_HORIZ,
                              LAYOUT_InnerSpacing, 4,
                              LAYOUT_AddChild, a, CHILD_NoDispose, TRUE,
                              LAYOUT_AddChild, b, CHILD_NoDispose, TRUE,
                              LAYOUT_AddChild, c, CHILD_NoDispose, TRUE,
                              LAYOUT_AddChild, d, CHILD_NoDispose, TRUE,
                              compact_last ? CHILD_WeightedWidth : TAG_IGNORE, 0,
                              TAG_DONE));
}

static bool add_row(struct view *view, const char *format, ...)
{
    char text[PATH_CAP + 96];
    va_list args;
    va_start(args, format);
    vsnprintf(text, sizeof(text), format, args);
    va_end(args);
    struct Node *node = AllocListBrowserNode(1, LBNCA_CopyText, TRUE, LBNCA_Text, text, TAG_DONE);
    if (!node)
        return false;
    AddTail(&view->rows, node);
    return true;
}

static void reset_rows(struct view *view)
{
    SetGadgetAttrs((struct Gadget *)view->list, view->window, NULL, LISTBROWSER_Labels, ~0UL, TAG_DONE);
    FreeListBrowserList(&view->rows);
    NewList(&view->rows);
}

static void display_rows(struct view *view)
{
    SetGadgetAttrs((struct Gadget *)view->list, view->window, NULL,
                   LISTBROWSER_Labels, &view->rows, LISTBROWSER_Top, 0,
                   LISTBROWSER_Selected, -1, TAG_DONE);
    RefreshGList((struct Gadget *)view->list, view->window, NULL, 1);
}

static unsigned long kib(uint64_t bytes)
{
    uint64_t units = (bytes + 1023) / 1024;
    return units > 0xffffffffu ? 0xffffffffu : (unsigned long)units;
}

static bool notes_rows(struct view *view, const char *notes)
{
    if (!*notes)
        return add_row(view, "No release notes supplied.");
    while (*notes) {
        size_t length = strcspn(notes, "\n\r");
        size_t width = length > 64 ? 64 : length;
        if (width < length) {
            size_t split = width;
            while (split > 0 && notes[split] != ' ')
                --split;
            if (split)
                width = split;
        }
        if (!add_row(view, "%.*s", (int)width, notes))
            return false;
        notes += width;
        while (*notes == ' ')
            ++notes;
        if (*notes == '\r')
            ++notes;
        if (*notes == '\n')
            ++notes;
    }
    return true;
}

static bool summary_rows(struct view *view)
{
    const struct preview *preview = &view->preview;
    const struct estimate *space = &preview->space;
    const struct manifest *last = &preview->updates[preview->count - 1];
    uint64_t need = required_space(space, view->backup_enabled);
    if (!add_row(view, "Preview target: BCWB %s (%lu update step%s)", last->to, (unsigned long)preview->count,
                 preview->count == 1 ? "" : "s") ||
        !add_row(view, "Operations: %lu addition%s, %lu replacement%s, %lu removal%s",
                 (unsigned long)space->operations[ADD_FILE], space->operations[ADD_FILE] == 1 ? "" : "s",
                 (unsigned long)space->operations[REPLACE_FILE], space->operations[REPLACE_FILE] == 1 ? "" : "s",
                 (unsigned long)space->operations[REMOVE_FILE], space->operations[REMOVE_FILE] == 1 ? "" : "s") ||
        !add_row(view, "Unique affected paths: %lu (%lu %s for backup)",
                 (unsigned long)space->unique, (unsigned long)space->existing, space->existing == 1 ? "exists" : "exist"))
        return false;
    if (preview->relaunch &&
        !add_row(view, "Relaunch BCWBUpdate after %s. Final target: %s.", last->to,
                 view->online ? view->catalogue.latest : preview->index.pack ? preview->index.to : last->to))
        return false;
    if (need > space->available) {
        if (!add_row(view, "Not enough disk space: %lu KiB more needed.", kib(need - space->available)))
            return false;
        if (view->backup_enabled && required_space(space, false) <= space->available &&
            !add_row(view, "Turning off backup fits the estimate. Keep your own backup."))
            return false;
    }
    return add_row(view, "Estimated peak: %lu KiB needed / %lu KiB free", kib(need), kib(space->available)) &&
           add_row(view, "Archive %lu + retained copies %lu + extraction %lu KiB",
                   kib(space->archive), kib(space->nested), kib(space->extracted)) &&
           add_row(view, "Growth %lu + overhead %lu + new backup %lu KiB",
                   kib(space->growth), kib(space->overhead), view->backup_enabled ? kib(space->backup) : 0) &&
           (!preview->relaunch || add_row(view, "Emergency updater copy: %lu KiB", kib(space->updater_reserve))) &&
           (view->online || (add_row(view, "Get offline archives from:") && add_row(view, RELEASES_URL))) &&
           add_row(view, "Updates can overwrite or remove customised files.") &&
           add_row(view, "Keep a separate backup and close other applications.") &&
           add_row(view, "Choose Install to approve these steps, or Cancel.");
}

static bool detail_rows(struct view *view)
{
    for (size_t i = 0; i < view->preview.count; ++i) {
        const struct manifest *update = &view->preview.updates[i];
        if (!add_row(view, "%s to %s%s", update->from, update->to, update->updater ? " (relaunch)" : ""))
            return false;
        for (size_t j = 0; j < update->operation_count; ++j) {
            const struct operation *op = &update->operations[j];
            if (!add_row(view, "  %s %s%s", action_name(op->action), op->path, op->directory ? "/" : ""))
                return false;
            if (op->after_drawer && !add_row(view, "    After removal of %s/", op->after_drawer))
                return false;
        }
        for (size_t j = 0; j < update->hook_count; ++j)
            if (!add_row(view, "  Install hook: %s", update->hooks[j].path))
                return false;
    }
    return true;
}

static bool release_rows(struct view *view)
{
    if (view->preview.index.pack &&
        (!add_row(view, "Service Pack %s to %s", view->preview.index.from, view->preview.index.to) ||
         !notes_rows(view, view->preview.index.notes)))
        return false;
    for (size_t i = 0; i < view->preview.count; ++i) {
        const struct manifest *update = &view->preview.updates[i];
        if (!add_row(view, "%s to %s", update->from, update->to) || !notes_rows(view, update->notes))
            return false;
    }
    return true;
}

static bool online_rows(struct view *view)
{
    const struct online_route *route = &view->route;
    const struct catalogue *catalogue = &view->catalogue;
    const struct step *last = &catalogue->steps[route->first + route->count - 1].step;
    if (!add_row(view, "Download to BCWB %s (%lu update step%s)", last->to,
                 (unsigned long)route->count, route->count == 1 ? "" : "s"))
        return false;
    if (last->updater && !add_row(view, "Relaunch after %s. Latest stable: %s.", last->to, catalogue->latest))
        return false;
    if (view->download_size_known) {
        if (!add_row(view, "Total %lu KiB. Still to download %lu KiB.", kib(route->bytes), kib(view->downloads.missing)))
            return false;
        if (view->downloads.required > view->downloads.available &&
            !add_row(view, "Download needs %lu KiB more free disk space.",
                     kib(view->downloads.required - view->downloads.available)))
            return false;
    } else if (!add_row(view, "Verified files will be reused. Download checks available space.")) {
        return false;
    }
    if (!add_row(view, "Choose Download to verify files and review the installation."))
        return false;
    for (size_t i = 0; i < route->count; ++i) {
        const struct catalogue_step *step = &catalogue->steps[route->first + i];
        if (!add_row(view, "%s to %s", step->step.from, step->step.to) || !notes_rows(view, step->notes))
            return false;
    }
    return true;
}

static void set_controls(struct view *view)
{
    bool pending = view->recovery.count != 0;
    bool available = !view->checking && !view->installing && !view->blocked && !pending;
    const bool disabled[CONTROL_COUNT] = {
        [OPEN] = !available, [ONLINE] = !available,
        [DETAILS] = !available || !view->ready, [NOTES] = !available || !view->ready,
        [BACKUP] = !available, [CANCEL] = view->installing,
        [HELP] = view->checking || view->installing,
        [INSTALL] = view->checking || view->installing || view->blocked || (!pending && !view->ready && !view->online)
    };
    for (unsigned i = OPEN; i < CONTROL_COUNT; ++i)
        SetGadgetAttrs((struct Gadget *)view->controls[i], view->window, NULL,
                       GA_Disabled, disabled[i], TAG_DONE);
    SetGadgetAttrs((struct Gadget *)view->controls[INSTALL], view->window, NULL,
                   GA_Text, pending ? "Resume update" : view->online && !view->ready ? "Download" : "Install", TAG_DONE);
}

static void refresh(struct view *view)
{
    reset_rows(view);
    bool ok = add_row(view, "Installed: BCWB %s", view->version);
    if (ok && view->report)
        ok = notes_rows(view, view->report);
    if (ok && view->recovery.count) {
        const struct recovery *r = &view->recovery;
        if (r->current < r->count) {
            const struct step *step = &r->steps[r->current];
            ok = add_row(view, "Interrupted update: %s to %s (step %lu of %lu)",
                         step->from, step->to, (unsigned long)r->current + 1, (unsigned long)r->count) &&
                 add_row(view, r->backup ? "The original backup will be kept." : "This operation had backup disabled.") &&
                 add_row(view, "Resume update rechecks retained packages and restarts this step.");
        } else {
            ok = add_row(view, "Installation finished. Cleanup still needs to complete.");
        }
        if (ok)
            ok = add_row(view, "Recovery guide: " RECOVERY_HELP);
    } else if (ok && view->ready) {
        if (view->page == FILES)
            ok = detail_rows(view);
        else if (view->page == RELEASE_NOTES)
            ok = release_rows(view);
        else
            ok = summary_rows(view);
    } else if (ok && view->online) {
        ok = online_rows(view);
    } else if (ok && !view->report) {
        ok = add_row(view, "Check online or choose one local update or Service Pack.") &&
             add_row(view, "Get offline archives from:") && add_row(view, RELEASES_URL);
    }
    display_rows(view);
    set_controls(view);
    if (!ok)
        requester(view->window, "Out of memory displaying the preview.");
}

static bool open_window(struct view *view)
{
    struct Screen *screen = LockPubScreen(NULL);
    if (!screen)
        return false;
    ULONG width = screen->Width > 520 ? 506 : screen->Width > 26 ? screen->Width - 26 : 300;
    ULONG height = screen->Height > 280 ? 240 : screen->Height > 70 ? screen->Height - 55 : 130;
    view->list = own(view, NewObject(LISTBROWSER_GetClass(), NULL,
        LISTBROWSER_Labels, &view->rows, LISTBROWSER_VerticalProp, TRUE,
        LISTBROWSER_HorizontalProp, TRUE, LISTBROWSER_MinVisible, 4, TAG_DONE));
    view->controls[BACKUP] = own(view, NewObject(CHECKBOX_GetClass(), NULL, GA_ID, BACKUP,
        GA_Text, "Back up affected files", GA_RelVerify, TRUE, CHECKBOX_Checked, TRUE, TAG_DONE));
    Object *sources = button_row(view, button(view, ONLINE, "Check online"),
                                 button(view, OPEN, "Open local LHA..."), view->controls[BACKUP],
                                 button(view, HELP, "Help"), true);
    Object *actions = button_row(view, button(view, DETAILS, "View file details"),
                                 button(view, NOTES, "Release notes"), button(view, INSTALL, "Install"),
                                 button(view, CANCEL, "Cancel"), false);
    view->gauge = own(view, NewObject(FUELGAUGE_GetClass(), NULL, GA_ReadOnly, TRUE,
        FUELGAUGE_Min, 0, FUELGAUGE_Max, 100, FUELGAUGE_Level, 0, FUELGAUGE_Percent, TRUE, TAG_DONE));
    Object *root = view->list && sources && actions && view->gauge ?
        NewObject(LAYOUT_GetClass(), NULL,
        LAYOUT_Orientation, LAYOUT_ORIENT_VERT, LAYOUT_InnerSpacing, 4,
        LAYOUT_SpaceOuter, FALSE,
        /* ReAction spacing uses 2 x 1 pixel strokes on our Workbench screen. */
        LAYOUT_LeftSpacing, 2, LAYOUT_RightSpacing, 2,
        LAYOUT_TopSpacing, 4, LAYOUT_BottomSpacing, 4,
        LAYOUT_AddChild, sources, CHILD_NoDispose, TRUE, CHILD_WeightedHeight, 0,
        LAYOUT_AddChild, view->list, CHILD_NoDispose, TRUE,
        LAYOUT_AddChild, view->gauge, CHILD_NoDispose, TRUE, CHILD_WeightedHeight, 0,
        LAYOUT_AddChild, actions, CHILD_NoDispose, TRUE, CHILD_WeightedHeight, 0, TAG_DONE) : NULL;
    if (root) {
        struct LayoutLimits limits = {0};
        LayoutLimits((struct Gadget *)root, &limits, screen->RastPort.Font, screen);
        ULONG min_width = limits.MinWidth + screen->WBorLeft + screen->WBorRight;
        if (width < limits.MinWidth)
            width = limits.MinWidth;
        view->object = NewObject(WINDOW_GetClass(), NULL, WA_Title, "BCWBUpdate",
            WA_PubScreen, screen, WA_InnerWidth, width, WA_InnerHeight, height,
            WA_Activate, TRUE, WA_CloseGadget, TRUE, WA_DragBar, TRUE, WA_DepthGadget, TRUE,
            WA_AutoAdjust, TRUE, WA_SizeGadget, TRUE, WA_SizeBBottom, TRUE,
            WA_MinWidth, min_width > 310 ? min_width : 310, WA_MinHeight, 125,
            WA_IDCMP, IDCMP_CLOSEWINDOW | IDCMP_GADGETUP | IDCMP_NEWSIZE,
            WINDOW_Position, WPOS_CENTERSCREEN, TAG_DONE);
        if (view->object) {
            SetAttrs(view->object, WINDOW_Layout, root, TAG_DONE);
            view->window = RA_OpenWindow(view->object);
        } else {
            DisposeObject(root);
        }
    }
    UnlockPubScreen(NULL, screen);
    return view->window && GetAttr(WINDOW_SigMask, view->object, &view->signals) && view->signals;
}

static bool check_cancel(void *context)
{
    struct view *view = context;
    ULONG event;
    UWORD code;
    while ((event = RA_HandleInput(view->object, &code)) != WMHI_LASTMSG) {
        ULONG type = event & WMHI_CLASSMASK;
        if (!view->installing && type == WMHI_CLOSEWINDOW)
            view->closing = true;
        if (!view->installing && type == WMHI_GADGETUP && (event & WMHI_GADGETMASK) == CANCEL) {
            if (view->checking)
                view->network_cancel = true;
            else
                view->closing = true;
        }
    }
    if ((SetSignal(0, SIGBREAKF_CTRL_C) & SIGBREAKF_CTRL_C) && !view->installing)
        view->closing = true;
    return view->closing || view->network_cancel;
}

static void progress_status(void *context, const char *message)
{
    struct view *view = context;
    reset_rows(view);
    add_row(view, "Installed: BCWB %s", view->version);
    add_row(view, "%s", view->installing || view->checking ? view->stage : "Verifying the selected archive...");
    add_row(view, "%s", message);
    if (view->installing)
        add_row(view, "Leave the Amiga switched on until this update finishes.");
    display_rows(view);
}

static void wait_for_reader(void *context, uint32_t signal)
{
    struct view *view = context;
    if (view->closing || view->network_cancel) {
        Wait(signal);
        return;
    }
    ULONG received = Wait(signal | view->signals | SIGBREAKF_CTRL_C);
    if ((received & SIGBREAKF_CTRL_C) && !view->installing)
        view->closing = true;
    if (check_cancel(view))
        progress_status(view, "Cancelling after the current archive read.");
}

static void reset_online(struct view *view)
{
    free_catalogue(&view->catalogue);
    view->online = false;
    view->download_size_known = false;
}

static void set_percent(struct view *view, unsigned percent)
{
    SetGadgetAttrs((struct Gadget *)view->gauge, view->window, NULL, FUELGAUGE_Level, percent, TAG_DONE);
}

static void select_preview(struct view *view, const char *path)
{
    reset_online(view);
    set_percent(view, 0);
    SetGadgetAttrs((struct Gadget *)view->controls[HELP], view->window, NULL, GA_Disabled, TRUE, TAG_DONE);
    struct problem error = {0};
    struct preview preview;
    struct offline_progress progress = {view, check_cancel, progress_status, wait_for_reader};
    bool ok = preview_local(path, view->version, &progress, &preview, &error);
    if (view->closing) {
        free_preview(&preview);
        return;
    }
    free_preview(&view->preview);
    view->ready = ok;
    view->page = SUMMARY;
    if (ok) {
        view->preview = preview;
        strcpy(view->source, path);
    } else {
        view->report = error.text;
    }
    refresh(view);
    view->report = NULL;
}

static void download_status(void *context, const struct step *step, uint64_t done, uint64_t total, uint32_t bytes)
{
    struct view *view = context;
    char text[128];
    if (step) {
        unsigned percent = total ? (unsigned)((done + bytes) * 100 / total) : 0;
        set_percent(view, percent > 100 ? 100 : percent);
        snprintf(text, sizeof(text), "BCWB %s to %s: %lu / %lu bytes",
                 step->from, step->to, (unsigned long)bytes, (unsigned long)step->archive.size);
    } else {
        snprintf(text, sizeof(text), "Catalogue received: %lu bytes", (unsigned long)bytes);
    }
    progress_status(view, text);
}

static void check_online(struct view *view)
{
    struct problem error = {0};
    struct online_progress progress = {{view, check_cancel, progress_status, wait_for_reader}, download_status};
    reset_online(view);
    free_preview(&view->preview);
    view->ready = false;
    view->page = SUMMARY;
    view->checking = true;
    view->network_cancel = false;
    set_controls(view);
    set_percent(view, 0);
    strcpy(view->stage, "Checking for online updates.");
    if (check_catalogue(&progress, &view->catalogue, &error) &&
        plan_online(&view->catalogue, view->version, &view->route, &error) == ONLINE_READY) {
        view->online = true;
        strcpy(view->stage, "Checking previously downloaded updates.");
        progress_status(view, "Verifying cache contents.");
        view->download_size_known = inspect_downloads(view->catalogue.steps + view->route.first,
            view->route.count, &progress.archive, &view->downloads, &error);
    }
    view->checking = false;
    if (view->network_cancel) {
        reset_online(view);
        problem(&error, "Online check cancelled.");
    }
    view->network_cancel = false;
    if (!view->closing) {
        view->report = error.text[0] ? error.text : NULL;
        refresh(view);
        view->report = NULL;
    }
}

static void download_selected(struct view *view)
{
    struct problem error = {0};
    struct online_progress progress = {{view, check_cancel, progress_status, wait_for_reader}, download_status};
    struct preview preview;
    view->checking = true;
    view->network_cancel = false;
    set_controls(view);
    set_percent(view, 0);
    strcpy(view->stage, "Downloading and verifying the selected updates.");
    progress_status(view, "Checking free space and previously downloaded files.");
    bool ok = preview_online(view->catalogue.steps + view->route.first, view->route.count,
                             &progress, &preview, &error);
    view->checking = false;
    if (view->network_cancel)
        problem(&error, "Download cancelled. Verified files are kept.");
    view->network_cancel = false;
    view->download_size_known = false;
    view->page = SUMMARY;
    if (ok) {
        free_preview(&view->preview);
        view->preview = preview;
        view->ready = true;
        set_percent(view, 100);
    }
    if (!view->closing) {
        view->report = ok ? NULL : error.text;
        refresh(view);
        view->report = NULL;
    }
}

static void apply_status(void *context, const struct step *step, size_t index, size_t count,
                         unsigned percent, const char *message)
{
    struct view *view = context;
    strcpy(view->version, step->from);
    snprintf(view->stage, sizeof(view->stage), "Step %lu of %lu: BCWB %s to %s",
             (unsigned long)index + 1, (unsigned long)count, step->from, step->to);
    set_percent(view, (unsigned)((index * 100 + percent) / count));
    progress_status(view, message);
    check_cancel(view);
}

static bool reload_operation(struct view *view, struct problem *error)
{
    struct recovery current;
    char version[VERSION_CAP];
    if (!load_recovery(&current, version, error)) {
        view->blocked = true;
        return false;
    }
    free(view->recovery.steps);
    view->recovery = current;
    strcpy(view->version, version);
    return true;
}

static void show_problem(struct view *view, const struct problem *error)
{
    view->report = error->text;
    refresh(view);
    view->report = NULL;
}

static void report_log_error(const struct problem *error)
{
    struct problem ignored;
    update_log(&ignored, "Stopped: %s", error->text);
}

static void install_steps(struct view *view, bool retry)
{
    struct problem error = {0};
    struct apply_progress progress = {
        .archive = {view, check_cancel, progress_status, wait_for_reader}, .step = apply_status
    };
    view->installing = true;
    set_controls(view);
    for (;;) {
        strcpy(view->stage, retry ? "Rechecking retained update packages." : "Preparing to apply the update.");
        bool ok = !retry || (update_log(&error, "Retry from installed BCWB %s.", view->version) &&
                             recheck_packages(&view->recovery, &progress.archive, &error));
        if (ok && apply_pending(&view->recovery, &progress, &error) &&
            finish_operation(&view->recovery, &error)) {
            const struct step *last = &view->recovery.steps[view->recovery.count - 1];
            bool relaunch = last->updater;
            strcpy(view->version, last->to);
            free(view->recovery.steps);
            memset(&view->recovery, 0, sizeof(view->recovery));
            free_preview(&view->preview);
            reset_online(view);
            view->ready = false;
            view->installing = false;
            set_percent(view, 100);
            view->report = relaunch ? "BCWBUpdate was replaced. Relaunch before checking for further updates." :
                           "Update completed. The installed version is recorded.";
            refresh(view);
            view->report = NULL;
            if (relaunch) {
                char text[320];
                snprintf(text, sizeof(text), "BCWB %s is installed. BCWBUpdate was replaced.\n\n"
                         "Close this window and relaunch BCWBUpdate. Check online or select the same "
                         "Service Pack to find any remaining updates.", view->version);
                ask(view->window, text, "Close");
                view->closing = true;
            } else if (ask(view->window, "BCWBUpdate completed. Reboot now or continue working and reboot later?",
                           "Reboot now|Later") == 1) {
                ColdReboot();
            }
            return;
        }
        report_log_error(&error);
        struct problem reload = {0};
        if (!reload_operation(view, &reload) || !view->recovery.count) {
            view->blocked = true;
            if (reload.text[0])
                error = reload;
            break;
        }
        show_problem(view, &error);
        if (ask(view->window, error.text, "Retry|Stop update") != 1)
            break;
        retry = true;
    }
    view->installing = false;
    show_problem(view, &error);
}

static void approve_install(struct view *view)
{
    if (view->blocked || view->installing)
        return;
    if (view->recovery.count) {
        if (ask(view->window, "Resume the recorded operation? Remaining packages will be verified and only the "
                "incomplete step will restart. Close other applications and leave the Amiga switched on.",
                "Resume update|Cancel") == 1)
            install_steps(view, true);
        return;
    }
    if (!view->ready)
        return;
    if (required_space(&view->preview.space, view->backup_enabled) > view->preview.space.available) {
        requester(view->window, view->online ?
                  "The preview estimates insufficient disk space. Free space and check online again." :
                  "The preview estimates insufficient disk space. Free space and open the archive again.");
        return;
    }
    const struct manifest *last = &view->preview.updates[view->preview.count - 1];
    char text[512];
    snprintf(text, sizeof(text), "Install BCWB %s to %s?\n\n"
             "This update can replace or remove customised files. Backup is %s. Keep a separate backup "
             "and close other applications. Leave the Amiga switched on until the update finishes.%s",
             view->version, last->to, view->backup_enabled ? "enabled" : "disabled",
             view->preview.relaunch ? "\n\nRelaunch BCWBUpdate after this operation." : "");
    if (ask(view->window, text, "Install|Cancel") != 1)
        return;
    view->installing = true;
    set_controls(view);
    set_percent(view, 0);
    strcpy(view->stage, "Preparing the approved update.");
    struct offline_progress progress = {view, check_cancel, progress_status, wait_for_reader};
    struct preview prepared = {0};
    struct recovery record = {0};
    struct problem error = {0};
    char approved_version[VERSION_CAP];
    strcpy(approved_version, view->version);
    bool ok = reload_operation(view, &error);
    if (ok && (view->recovery.count || strcmp(view->version, approved_version)))
        ok = problem(&error, "The operation record or installed version changed. Review the current installation.");
    bool log_started = ok && start_update_log(view->version, view->backup_enabled, &error);
    ok = log_started;
    if (ok && view->online) {
        ok = prepare_online(view->catalogue.steps + view->route.first, view->route.count, view->backup_enabled,
                            &progress, &prepared, &record, &error);
        if (!ok) {
            free_preview(&view->preview);
            view->ready = false;
            view->download_size_known = false;
            view->page = SUMMARY;
        }
    } else if (ok) {
        ok = prepare_local(view->source, view->version, &view->preview, view->backup_enabled,
                           &progress, &prepared, &record, &error);
    }
    if (ok && record.backup) {
        strcpy(view->stage, "Preparing the original backup.");
        ok = update_log(&error, "Verified and retained %lu packages. Preparing backup.", (unsigned long)record.count) &&
             prepare_backup(&prepared, progress_status, view, &error) &&
             update_log(&error, "Original backup prepared.");
    } else if (ok) {
        ok = update_log(&error, "Verified and retained %lu packages. Backup disabled.", (unsigned long)record.count);
    }
    free_preview(&prepared);
    bool attempted_save = ok;
    if (ok)
        ok = save_recovery(&record, &error);
    if (ok) {
        view->recovery = record;
        install_steps(view, false);
        return;
    }
    if (log_started)
        report_log_error(&error);
    if (attempted_save) {
        struct problem reload = {0};
        if (!reload_operation(view, &reload) || !view->recovery.count) {
            view->blocked = true;
            if (reload.text[0])
                error = reload;
        }
    } else if (record.count) {
        struct problem cleanup = {0};
        if (!clean_operation(record.count, &cleanup)) {
            report_log_error(&cleanup);
            error = cleanup;
        }
    }
    free(record.steps);
    view->installing = false;
    show_problem(view, &error);
    requester(view->window, error.text);
}

static void pick_archive(struct view *view)
{
    struct FileRequester *request = AllocAslRequest(ASL_FileRequest, NULL);
    if (!request) {
        requester(view->window, "Could not open the local archive requester.");
        return;
    }
    char folder[PATH_CAP];
    strcpy(folder, view->last_path);
    *FilePart(folder) = '\0';
    bool selected = AslRequestTags(request, ASLFR_Window, view->window, ASLFR_SleepWindow, TRUE,
        ASLFR_TitleText, "Select a BCWB update or Service Pack",
        ASLFR_InitialDrawer, folder[0] ? folder : "SYS:", ASLFR_RejectIcons, TRUE,
        ASLFR_DoMultiSelect, FALSE, ASLFR_DoPatterns, TRUE, ASLFR_InitialPattern, "#?.lha", TAG_DONE);
    char path[PATH_CAP];
    bool valid = selected && request->fr_File[0] && strlen((const char *)request->fr_Drawer) < sizeof(path);
    if (valid) {
        strcpy(path, (const char *)request->fr_Drawer);
        valid = AddPart(path, request->fr_File, sizeof(path));
    }
    FreeAslRequest(request);
    if (valid) {
        strcpy(view->last_path, path);
        select_preview(view, path);
    } else if (selected) {
        requester(view->window, "Select one local LHA with a path shorter than 512 bytes.");
    }
}

static void event_loop(struct view *view)
{
    while (!view->closing) {
        UWORD code;
        ULONG event = RA_HandleInput(view->object, &code);
        if (event == WMHI_LASTMSG) {
            if (Wait(view->signals | SIGBREAKF_CTRL_C) & SIGBREAKF_CTRL_C)
                view->closing = true;
            continue;
        }
        switch (event & WMHI_CLASSMASK) {
        case WMHI_CLOSEWINDOW:
            view->closing = true;
            break;
        case WMHI_GADGETUP:
            switch (event & WMHI_GADGETMASK) {
            case OPEN:
                pick_archive(view);
                break;
            case ONLINE:
                check_online(view);
                break;
            case HELP:
                open_help(view->window);
                break;
            case DETAILS:
            case NOTES:
                if (view->ready) {
                    enum page target = (event & WMHI_GADGETMASK) == DETAILS ? FILES : RELEASE_NOTES;
                    view->page = view->page == target ? SUMMARY : target;
                    refresh(view);
                }
                break;
            case BACKUP: {
                ULONG checked = TRUE;
                GetAttr(CHECKBOX_Checked, view->controls[BACKUP], &checked);
                view->backup_enabled = checked != 0;
                view->page = SUMMARY;
                refresh(view);
                break;
            }
            case CANCEL:
                view->closing = true;
                break;
            case INSTALL:
                if (view->online && !view->ready && !view->recovery.count)
                    download_selected(view);
                else
                    approve_install(view);
                break;
            }
        }
    }
}

int main(int argc, char **argv)
{
    struct view view = {.backup_enabled = true, .cli = argc > 0};
    struct problem error = {0};
    if (argc > 2) {
        fputs("Usage: BCWBUpdate [local-archive.lha]\n", stderr);
        return RETURN_ERROR;
    }
    IntuitionBase = (struct IntuitionBase *)OpenLibrary("intuition.library", 47);
    if (!IntuitionBase) {
        if (view.cli)
            fputs("BCWBUpdate requires AmigaOS 3.2.\n", stderr);
        return RETURN_ERROR;
    }
    static const char *const names[] = {"window.class", "gadgets/layout.gadget",
        "gadgets/button.gadget", "gadgets/checkbox.gadget", "gadgets/listbrowser.gadget", "asl.library",
        "gadgets/fuelgauge.gadget"};
    struct Library **const libraries[] = {&WindowBase, &LayoutBase, &ButtonBase, &CheckBoxBase,
        &ListBrowserBase, &AslBase, &FuelGaugeBase};
    unsigned opened = 0;
    int result = RETURN_ERROR;
    struct SignalSemaphore instance;
    bool claimed = claim_instance(&instance);
    NewList(&view.rows);
    if (!claimed) {
        problem(&error, "BCWBUpdate is already open.");
        goto failed;
    }
    if (!reload_operation(&view, &error))
        goto failed;
    for (; opened < sizeof(libraries) / sizeof(libraries[0]); ++opened) {
        *libraries[opened] = OpenLibrary((CONST_STRPTR)names[opened], 47);
        if (!*libraries[opened]) {
            problem(&error, "Could not open %s version 47.", names[opened]);
            goto failed;
        }
    }
    if (!open_window(&view)) {
        problem(&error, "Could not open the ReAction window on the current Workbench screen.");
        goto failed;
    }
    refresh(&view);
    if (view.recovery.count && view.recovery.current == view.recovery.count)
        install_steps(&view, false);
    else if (!view.recovery.count && argc == 2) {
        if (strlen(argv[1]) < sizeof(view.source))
            select_preview(&view, argv[1]);
        else
            requester(view.window, "Select a local LHA with a path shorter than 512 bytes.");
    }
    event_loop(&view);
    result = RETURN_OK;
    goto cleanup;

failed:
    if (view.cli && !view.window)
        fprintf(stderr, "%s\n", error.text);
    requester(view.window, error.text);
cleanup:
    if (view.object)
        DisposeObject(view.object);
    while (view.owned_count)
        DisposeObject(view.owned[--view.owned_count]);
    if (ListBrowserBase)
        FreeListBrowserList(&view.rows);
    free_preview(&view.preview);
    free_catalogue(&view.catalogue);
    free(view.recovery.steps);
    if (claimed)
        RemSemaphore(&instance);
    while (opened)
        CloseLibrary(*libraries[--opened]);
    CloseLibrary((struct Library *)IntuitionBase);
    return result;
}
