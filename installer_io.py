"""Filesystem operations shared by installation and skill updates."""
from contextlib import contextmanager
import fcntl
import os
from pathlib import Path
import tempfile


def checked_path(target, relative):
    parts = relative.split('/')
    if any(part in ('', '.', '..', '.git') for part in parts) or any(
        ord(char) < 32 for char in relative
    ):
        raise ValueError(f'invalid destination: {relative!r}')
    path = target
    for index, part in enumerate(parts):
        path /= part
        if path.is_symlink():
            raise ValueError(f'symlink in destination path: {path}')
        if path.exists():
            expected = path.is_file() if index == len(parts) - 1 else path.is_dir()
            if not expected:
                raise ValueError(f'incompatible destination path: {path}')
    return path


def atomic_write(path, data, mode, *, replace=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        temporary = Path(tmp.name)
        try:
            with tmp:
                tmp.write(data)
                os.fchmod(tmp.fileno(), mode)
            if replace:
                temporary.replace(path)
            else:
                try:
                    os.link(temporary, path)
                except FileExistsError:
                    return False
            return True
        finally:
            temporary.unlink(missing_ok=True)


@contextmanager
def install_lock(target, dry_run):
    if dry_run:
        yield
        return
    target.mkdir(parents=True, exist_ok=True)
    fd = os.open(target, os.O_RDONLY | os.O_DIRECTORY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        os.close(fd)
