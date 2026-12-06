"""Exclusive lock on an open file: flock on Linux (laptop), msvcrt on Windows (PC1). Open the file with mode "a":
on Windows, truncating a file another process holds a lock on fails."""
import os
import time

if os.name == "nt":
    import msvcrt
else:
    import fcntl


def _nt_lock(fh, block=True):
    while True:
        fh.seek(0)
        try:
            msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
            return
        except OSError:
            if not block:
                raise BlockingIOError("file is locked") from None
            time.sleep(0.2)


def _nt_unlock(fh):
    fh.seek(0)
    msvcrt.locking(fh.fileno(), msvcrt.LK_UNLCK, 1)


def lock(fh, block=True):
    """Raises BlockingIOError when block=False and another process holds the lock."""
    if os.name == "nt":
        _nt_lock(fh, block)
    else:
        fcntl.flock(fh, fcntl.LOCK_EX | (0 if block else fcntl.LOCK_NB))


def unlock(fh):
    if os.name == "nt":
        _nt_unlock(fh)
    else:
        fcntl.flock(fh, fcntl.LOCK_UN)
