"""Read regular LHA file members with host libarchive."""

import ctypes
from ctypes.util import find_library
from functools import lru_cache
import os
from pathlib import Path
import stat


CHUNK_SIZE = 64 * 1024


@lru_cache(maxsize=1)
def libarchive():
    name = os.environ.get("BCWB_LIBARCHIVE") or find_library("archive")
    if not name:
        raise ValueError("Host libarchive is required. Set BCWB_LIBARCHIVE to the library path.")
    library = ctypes.CDLL(name)
    ptr, text, integer = ctypes.c_void_p, ctypes.c_char_p, ctypes.c_int
    signatures = {
        "archive_read_new": (ptr, ()),
        "archive_read_free": (integer, (ptr,)),
        "archive_error_string": (text, (ptr,)),
        "archive_read_support_format_lha": (integer, (ptr,)),
        "archive_read_set_format_option": (integer, (ptr, text, text, text)),
        "archive_read_open_filename": (integer, (ptr, text, ctypes.c_size_t)),
        "archive_read_next_header": (integer, (ptr, ctypes.POINTER(ptr))),
        "archive_read_data": (ctypes.c_ssize_t, (ptr, ptr, ctypes.c_size_t)),
        "archive_entry_pathname_utf8": (text, (ptr,)),
        "archive_entry_filetype": (ctypes.c_uint, (ptr,)),
        "archive_entry_size": (ctypes.c_int64, (ptr,)),
        "archive_entry_symlink": (text, (ptr,)),
        "archive_entry_hardlink": (text, (ptr,)),
    }
    for symbol, (result, arguments) in signatures.items():
        function = getattr(library, symbol)
        function.restype = result
        function.argtypes = arguments
    return library


class LhaReader:
    """Expose headers and byte streams without extracting archive paths."""

    def __init__(self, path):
        self.path = Path(path)
        self.library = libarchive()
        self.handle = None

    def check(self, status):
        if status != 0:
            message = self.library.archive_error_string(self.handle)
            detail = message.decode("utf-8", errors="replace") if message else f"status {status}"
            raise ValueError(f"{self.path.name}: {detail}")

    def __enter__(self):
        library = self.library
        self.handle = library.archive_read_new()
        if not self.handle:
            raise OSError("Could not allocate the LHA reader.")
        try:
            self.check(library.archive_read_support_format_lha(self.handle))
            self.check(library.archive_read_set_format_option(
                self.handle, b"lha", b"hdrcharset", b"ISO-8859-1"
            ))
            self.check(library.archive_read_open_filename(self.handle, os.fsencode(self.path), CHUNK_SIZE))
        except BaseException:
            library.archive_read_free(self.handle)
            self.handle = None
            raise
        return self

    def __exit__(self, *_):
        self.library.archive_read_free(self.handle)
        self.handle = None

    def members(self):
        library = self.library
        entry = ctypes.c_void_p()
        while True:
            status = library.archive_read_next_header(self.handle, ctypes.byref(entry))
            if status == 1:  # ARCHIVE_EOF
                return
            self.check(status)
            name = library.archive_entry_pathname_utf8(entry)
            if (not name or library.archive_entry_filetype(entry) != stat.S_IFREG
                    or library.archive_entry_symlink(entry) is not None
                    or library.archive_entry_hardlink(entry) is not None):
                raise ValueError(f"{self.path.name}: expected a named regular file in the LHA.")
            yield name.decode("utf-8"), library.archive_entry_size(entry)

    def chunks(self):
        buffer = ctypes.create_string_buffer(CHUNK_SIZE)
        view = memoryview(buffer).cast("B")
        while True:
            length = self.library.archive_read_data(self.handle, buffer, len(buffer))
            if length == 0:
                return
            if length < 0:
                self.check(length)
            yield bytes(view[:length])
