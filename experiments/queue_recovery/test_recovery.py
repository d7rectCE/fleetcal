"""Regression coverage for transient Windows publication failures; no simulation."""

import ctypes
import json
import os
import threading
from ctypes import wintypes
from unittest.mock import patch

import breadth_resume as recovery
import pytest


def test_transient_permission_denial_preserves_payload(tmp_path):
    target = tmp_path / "status.json"
    target.write_text('{"completed": 1}', encoding="utf-8")
    original = os.replace
    calls = []

    def blocked_twice(source, destination):
        calls.append(1)
        if len(calls) <= 2:
            raise PermissionError("reader temporarily denies delete sharing")
        original(source, destination)

    with patch.object(recovery.os, "replace", side_effect=blocked_twice):
        recovery.atomic_json_with_retry(target, {"completed": 2, "text": "готово"})
    assert len(calls) == 3
    assert json.loads(target.read_text(encoding="utf-8")) == {"completed": 2, "text": "готово"}
    assert not target.with_suffix(".tmp").exists()


def test_permanent_denial_is_not_silenced(tmp_path):
    target, source = tmp_path / "status.json", tmp_path / "status.tmp"
    target.write_text("old", encoding="utf-8")
    source.write_text("new", encoding="utf-8")
    with (
        patch.object(recovery.os, "replace", side_effect=PermissionError("persistent denial")),
        pytest.raises(PermissionError),
    ):
        recovery.replace_with_retry(source, target, timeout=0)
    assert target.read_text() == "old" and source.read_text() == "new"


def test_other_io_errors_propagate(tmp_path):
    with (
        patch.object(recovery.os, "replace", side_effect=OSError("disk failure")),
        pytest.raises(OSError, match="disk failure"),
    ):
        recovery.replace_with_retry(tmp_path / "a", tmp_path / "b")


@pytest.mark.skipif(os.name != "nt", reason="Win32 delete-sharing regression")
def test_real_windows_reader_lock(tmp_path):
    target = tmp_path / "status.json"
    target.write_text('{"completed": 1}', encoding="utf-8")
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.CreateFileW.argtypes = [
        wintypes.LPCWSTR,
        wintypes.DWORD,
        wintypes.DWORD,
        ctypes.c_void_p,
        wintypes.DWORD,
        wintypes.DWORD,
        wintypes.HANDLE,
    ]
    kernel.CreateFileW.restype = wintypes.HANDLE
    kernel.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel.CloseHandle.restype = wintypes.BOOL
    handle = kernel.CreateFileW(str(target), 0x80000000, 3, None, 3, 0x80, None)
    assert handle != wintypes.HANDLE(-1).value
    try:
        probe = tmp_path / "probe.tmp"
        probe.write_text("probe", encoding="utf-8")
        with pytest.raises(PermissionError):
            os.replace(probe, target)
    except BaseException:
        kernel.CloseHandle(handle)
        raise
    timer = threading.Timer(0.3, kernel.CloseHandle, args=(handle,))
    timer.start()
    try:
        recovery.atomic_json_with_retry(target, {"completed": 2})
    finally:
        timer.join()
    assert json.loads(target.read_text()) == {"completed": 2}
