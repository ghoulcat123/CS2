"""Owner-run, no-echo secret entry. Run in your own Windows PowerShell console."""

import argparse
import ctypes
import getpass
import json
import os
import subprocess
import sys
from ctypes import wintypes

from cs2_intelligence.local_secret import save_cito_key
from cs2_intelligence.settings import ROOT


def console_capabilities():
    available = False
    if os.name == "nt":
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel.GetStdHandle.restype = wintypes.HANDLE
        kernel.GetConsoleMode.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD)]
        mode = wintypes.DWORD()
        available = bool(kernel.GetConsoleMode(kernel.GetStdHandle(-10), ctypes.byref(mode)))
    return {
        "stdin_is_tty": bool(sys.stdin and sys.stdin.isatty()),
        "windows_console_input_available": available,
    }


def check_private_acl():
    # Inspect ACL metadata only. Fail closed if another identity has an allow grant.
    paths = [ROOT / ".env", ROOT / ".secrets"]
    literals = ",".join("'" + str(p).replace("'", "''") + "'" for p in paths)
    command = (
        "$ErrorActionPreference='Stop'; "
        "$ownerSid=[System.Security.Principal.WindowsIdentity]::GetCurrent().User.Value; "
        f"foreach($path in @({literals})) {{ "
        "if([System.IO.Directory]::Exists($path)) { "
        "$acl=[System.IO.Directory]::GetAccessControl($path) } else { "
        "$acl=[System.IO.File]::GetAccessControl($path) }; "
        "$rules=$acl.GetAccessRules($true,$true,[System.Security.Principal.SecurityIdentifier]); "
        "foreach($ace in $rules) { $sid=$ace.IdentityReference; "
        "if($ace.AccessControlType -eq 'Allow' -and $sid.Value -ne $ownerSid) { exit 1 } "
        "} }; exit 0"
    )
    check = subprocess.run(
        ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", command],
        capture_output=True,
        timeout=15,
        check=False,
    )
    if check.returncode:
        raise ValueError("owner_only_acl_check_failed")
    return paths


def record_status(status, capabilities):
    from cs2_intelligence.providers.safety import safe_path

    path = safe_path(ROOT / ".secrets/cito-key-setup-status.json")
    path.write_text(json.dumps({"status": status, **capabilities}, indent=2))


def masked_window(paths, capabilities):
    import tkinter as tk

    window = tk.Tk()
    window.title("CS2 — private Cito key setup")
    window.resizable(False, False)
    tk.Label(
        window,
        text="Paste your personal Cito API key below.\n"
        "It stays local; automatic collection remains disabled.",
        padx=24,
        pady=16,
    ).pack()
    entry = tk.Entry(window, show="*", width=58)
    entry.pack(padx=24, pady=8)
    label = tk.Label(window, text="", wraplength=440, padx=24, pady=12)
    label.pack()

    def save():
        try:
            check_private_acl()
            save_cito_key(paths[0], paths[1], entry.get().strip())
        except Exception:
            entry.delete(0, tk.END)
            label.config(
                text="Save stopped safely. Check the key and try again; no value was logged."
            )
            record_status("window_save_rejected", capabilities)
            return
        entry.delete(0, tk.END)
        entry.config(state="disabled")
        button.config(state="disabled")
        label.config(text="Saved privately. You can close this window and tell Codex it is saved.")
        record_status("saved_privately", capabilities)

    button = tk.Button(window, text="Save key privately", command=save)
    button.pack(pady=8)
    tk.Button(window, text="Close", command=window.destroy).pack(pady=(0, 16))
    record_status("masked_window_ready", capabilities)
    entry.focus_set()
    window.mainloop()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--diagnose", action="store_true")
    parser.add_argument("--window", action="store_true")
    args = parser.parse_args()
    capabilities = console_capabilities()
    paths = check_private_acl()
    if args.diagnose:
        record_status("preflight_checked", capabilities)
        return
    if args.window:
        masked_window(paths, capabilities)
        return
    if not all(capabilities.values()) or sys.stdin is not sys.__stdin__:
        record_status("secure_console_unavailable", capabilities)
        raise ValueError("private_windows_console_required")
    print("Enter your personal Cito key below. Input is hidden; collection stays disabled.")
    key = getpass.getpass("Cito API key (hidden): ")
    save_cito_key(paths[0], paths[1], key.strip())
    key = None
    record_status("saved_privately", capabilities)
    print("Saved privately to project .env. Automatic collection remains disabled.")


if __name__ == "__main__":
    try:
        main()
    except (Exception, KeyboardInterrupt):
        raise SystemExit("Key setup stopped. No credential value was displayed.") from None
