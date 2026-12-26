"""Verify that the real CLI reads a GGUF under a non-ASCII path without model weights."""
import struct
import subprocess
import sys
import tempfile
from pathlib import Path


def gguf_string(value):
    return struct.pack("<Q", len(value)) + value


def main(executable):
    with tempfile.TemporaryDirectory(prefix="Тест пути 音声 ", dir=Path.cwd()) as folder:
        check_path(executable, Path(folder))


def check_path(executable, folder):
    model = folder / "модель.gguf"
    # A metadata-only GGUF. Reaching architecture dispatch proves the file was read.
    data = (struct.pack("<4sIQQ", b"GGUF", 3, 0, 1)
            + gguf_string(b"general.architecture") + struct.pack("<I", 8)
            + gguf_string(b"stemlab_test"))
    model.write_bytes(data + bytes(-len(data) % 32))
    result = subprocess.run(
        [executable, "--model", str(model), "--input", "input.wav"],
        capture_output=True, timeout=30)
    expected = str(model).encode("utf-8") + b": unsupported architecture 'stemlab_test'"
    if result.returncode != 1 or expected not in result.stderr:
        raise RuntimeError(f"GGUF path failed ({result.returncode}): {result.stderr!r}")


if __name__ == "__main__":
    main(sys.argv[1])
