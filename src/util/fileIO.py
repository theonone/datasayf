import os
from pathlib import Path
import shutil
import stat


def create_dir(path: Path, soft = True):
    path.mkdir(parents=True, exist_ok=soft, mode=0o700)


def create_file(path: Path):
    create_dir(path.parent)
    fd = os.open(
        path,
        os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
        0o600,
    )
    os.close(fd)


def read_file(path: Path) -> bytes:
    return path.read_bytes()


def write_file(path: Path, data: bytes):
    create_dir(path.parent)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_NOFOLLOW, 0o600)
    try:
        os.fchmod(fd, 0o600)
        os.ftruncate(fd, 0)
        with os.fdopen(fd, "wb") as file:
            fd = -1
            file.write(data)
    finally:
        if fd != -1:
            os.close(fd)

def copy_file(source: Path, destination: Path):
    data = read_file(source)
    write_file(destination, data)