DOCKER ?= docker
BUILD_DIR ?= ../../tmp/bcwb-update-build
AMIGA_IMAGE := $(shell cat gcc-image)

common_sources := manifest.c preview.c self_replace.c ui_text.c vendor/wjcryptlib/WjCryptLib_Sha256.c
native_sources := native_main.c offline_dos.c online.c apply_dos.c recovery.c backup.c \
	download.c vendor/aminetxduo/fetchurl.c
warnings := -Wall -Wextra -Werror

.PHONY: all native check host-check
all: native

native:
	mkdir -p "$(BUILD_DIR)"
	$(DOCKER) run --rm --pull=never --network=none --user "$$(id -u):$$(id -g)" \
		-v "$(CURDIR):/src:ro" -v "$(abspath $(BUILD_DIR)):/out" -w /src "$(AMIGA_IMAGE)" \
		m68k-amigaos-gcc -std=gnu99 $(warnings) -Os -m68020 -msoft-float -noixemul \
		-DNO_INLINE_STDARG $(native_sources) $(common_sources) \
		-Wl,-u,___stkinit -s -lamiga -o /out/BCWBUpdate

check: native host-check

host-check:
	mkdir -p "$(BUILD_DIR)"
	$(CC) $(CPPFLAGS) $(CFLAGS) -std=c99 $(warnings) -I. \
		host_check.c dependency_check.c $(common_sources) $(LDFLAGS) -o "$(BUILD_DIR)/host-check"
	"$(BUILD_DIR)/host-check"
	$(CC) $(CPPFLAGS) $(CFLAGS) -std=c99 $(warnings) -I. -Itests/include \
		tests/recovery_check.c recovery.c manifest.c vendor/wjcryptlib/WjCryptLib_Sha256.c \
		$(LDFLAGS) -o "$(BUILD_DIR)/recovery-check"
	"$(BUILD_DIR)/recovery-check"
	$(CC) $(CPPFLAGS) $(CFLAGS) -std=c99 $(warnings) -I. \
		tests/online_check.c online.c manifest.c preview.c vendor/wjcryptlib/WjCryptLib_Sha256.c \
		$(LDFLAGS) -o "$(BUILD_DIR)/online-check"
	"$(BUILD_DIR)/online-check"
