"""Primitives de recette propres au namespace Linux jetable de QGIS Desktop."""
import os


def named_temporary_files():
    # Certains noyaux refusent linkat(/proc/self/fd/N) pour un inode O_TMPFILE
    # dans le namespace Bubblewrap. Qt prend son chemin mkstemp si le système
    # annonce dès openat que les fichiers anonymes sont indisponibles.
    import ctypes as c
    import errno
    from qgis.PyQt.QtCore import QTemporaryFile
    probe = QTemporaryFile()
    if probe.open() and probe.fileName():
        return
    class Argument(c.Structure):
        _fields_ = [("arg", c.c_uint), ("op", c.c_uint), ("mask", c.c_uint64), ("value", c.c_uint64)]
    lib = c.CDLL("libseccomp.so.2")
    lib.seccomp_init.restype = c.c_void_p
    ctx = c.c_void_p(lib.seccomp_init(0x7fff0000))  # SCMP_ACT_ALLOW
    bit = os.O_TMPFILE & ~os.O_DIRECTORY
    try:
        for name, argument in ((b"openat", 2), (b"open", 1)):
            syscall = lib.seccomp_syscall_resolve_name(name)
            if syscall >= 0:
                assert lib.seccomp_rule_add_array(ctx, 0x50000 | errno.EOPNOTSUPP, syscall, 1,
                                                  c.byref(Argument(argument, 7, bit, bit))) == 0
        assert lib.seccomp_load(ctx) == 0
    finally:
        lib.seccomp_release(ctx)
    probe = QTemporaryFile()
    assert probe.open() and probe.fileName()
