"""Private native-parser subprocess. Parent installs resource limits before releasing stdin."""

import ctypes
import json
import os
import subprocess
import sys
from ctypes import wintypes
from pathlib import Path


def windows_job(process):
    if os.name != "nt":
        raise ValueError("bounded_worker_requires_windows")

    class Basic(ctypes.Structure):
        _fields_ = [
            ("process_time", ctypes.c_int64),
            ("job_time", ctypes.c_int64),
            ("flags", wintypes.DWORD),
            ("min_working", ctypes.c_size_t),
            ("max_working", ctypes.c_size_t),
            ("active", wintypes.DWORD),
            ("affinity", ctypes.c_size_t),
            ("priority", wintypes.DWORD),
            ("scheduling", wintypes.DWORD),
        ]

    class IO(ctypes.Structure):
        _fields_ = [(name, ctypes.c_uint64) for name in ("r", "w", "o", "rb", "wb", "ob")]

    class Extended(ctypes.Structure):
        _fields_ = [
            ("basic", Basic),
            ("io", IO),
            ("process_memory", ctypes.c_size_t),
            ("job_memory", ctypes.c_size_t),
            ("peak_process", ctypes.c_size_t),
            ("peak_job", ctypes.c_size_t),
        ]

    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.CreateJobObjectW.restype = wintypes.HANDLE
    kernel.SetInformationJobObject.argtypes = [
        wintypes.HANDLE,
        ctypes.c_int,
        ctypes.c_void_p,
        wintypes.DWORD,
    ]
    kernel.AssignProcessToJobObject.argtypes = [wintypes.HANDLE, wintypes.HANDLE]
    kernel.CloseHandle.argtypes = [wintypes.HANDLE]
    handle = kernel.CreateJobObjectW(None, None)
    limits = Extended()
    limits.basic.flags = 0x2000 | 0x100 | 0x2 | 0x8  # kill on close, memory, CPU, active count
    limits.basic.process_time = 120 * 10_000_000
    limits.basic.active = 1
    limits.process_memory = 2 * 1024**3
    if (
        not handle
        or not kernel.SetInformationJobObject(
            handle, 9, ctypes.byref(limits), ctypes.sizeof(limits)
        )
        or not kernel.AssignProcessToJobObject(handle, wintypes.HANDLE(int(process._handle)))
    ):
        if handle:
            kernel.CloseHandle(handle)
        raise ValueError("parser_resource_limit_failed")
    return lambda: kernel.CloseHandle(handle)


def run_bounded(demo, manifest, evidence, *, timeout=180):
    from cs2_intelligence.settings import ROOT

    environment = {
        k: v for k, v in os.environ.items() if not k.upper().startswith(("CS2_", "PGPASSWORD"))
    }
    process = subprocess.Popen(
        [sys.executable, "-m", __name__],
        cwd=ROOT,
        env=environment,
        stdin=subprocess.PIPE,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    close = None
    try:
        close = windows_job(process)
        process.communicate(
            json.dumps([str(Path(p).absolute()) for p in (demo, manifest, evidence)]).encode(),
            timeout=timeout,
        )
        if process.returncode != 0:
            raise ValueError("native_parser_failed_quarantined")
    except subprocess.TimeoutExpired:
        raise ValueError("native_parser_timeout") from None
    finally:
        if close:
            close()  # kill job/process tree before waiting
        if process.poll() is None:
            process.kill()
        process.wait(timeout=10)


def child():
    from cs2_intelligence.providers.safety import safe_path, strict_json
    from cs2_intelligence.settings import ROOT
    from cs2_intelligence.sports.cs2.intake import DemoManifest, ingest

    paths = strict_json(sys.stdin.buffer.read(65536))
    if not isinstance(paths, list) or len(paths) != 3:
        raise ValueError("invalid_worker_request")
    demo, manifest, evidence = map(Path, paths)
    parsed = DemoManifest.model_validate_json(safe_path(manifest, max_bytes=65536).read_bytes())
    ingest(demo, parsed, evidence, ROOT / "datasets")


if __name__ == "__main__":
    try:
        child()
    except Exception:
        sys.exit(1)
