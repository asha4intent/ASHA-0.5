# ASHA 0.5.i.coshop.0.2 · common/platform_env.py — what differs between macOS, Windows and Linux, in one place
# © 2026 Srinivasa M. Kasturi — Apache-2.0 — linkedin.com/in/skasturi · Excavated with AI
"""Units start with a deliberately small environment. The few extra names each platform needs are listed here,
and nothing else is passed: no tokens, no proxies, no keys — except where a unit needs them (child_env)."""
import os
import subprocess  # nosec B404 - fixed argv to Windows icacls only
import sys

WINDOWS = os.name == "nt"
# Windows Python cannot start sockets, cryptography or random without these.
_KEEP = (["SYSTEMROOT", "WINDIR", "TEMP", "TMP", "USERNAME", "USERPROFILE", "APPDATA", "LOCALAPPDATA", "PATHEXT", "COMSPEC"]
         if WINDOWS else ["HOME", "LANG", "LC_ALL", "TMPDIR", "USER", "LOGNAME"])
# Only the fetcher may see these: a proxy, if the shopper's network needs one.
FETCHER_ONLY = ["HTTPS_PROXY", "https_proxy", "NO_PROXY", "no_proxy", "SSL_CERT_FILE"]


def child_env(root, unit=None, extra=None):
    env = {"PATH": os.environ.get("PATH", ""), "PYTHONPATH": root, "PYTHONDONTWRITEBYTECODE": "1",
           "PYTHONSAFEPATH": "1", "PYTHONUTF8": "1"}
    for k in _KEEP:
        if os.environ.get(k):
            env[k] = os.environ[k]
    if unit in ("fetcher", "warden"):   # the warden passes them on to the fetcher only
        for k in FETCHER_ONLY:
            if os.environ.get(k):
                env[k] = os.environ[k]
    env.update(extra or {})
    return env


def new_group_kwargs():
    """Each unit in its own process group, so a kill reaches it and nothing else."""
    if WINDOWS:
        return {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP}
    return {"start_new_session": True}


def stop_process(p, wait_s=1.0):
    """Polite stop, then forced stop. Returns when the process has ended (or after the forced stop's wait)."""
    if p is None or p.poll() is not None:
        return
    try:
        if WINDOWS:
            p.terminate()                      # TerminateProcess: units hold no state that needs a clean exit
        else:
            import signal
            os.killpg(p.pid, signal.SIGTERM)
    except (ProcessLookupError, OSError):
        pass
    try:
        p.wait(timeout=wait_s)
    except subprocess.TimeoutExpired:
        try:
            if WINDOWS:
                p.kill()
            else:
                import signal
                os.killpg(p.pid, signal.SIGKILL)
        except (ProcessLookupError, OSError):
            pass
        p.wait(timeout=2.0)


def make_private(path, is_dir=False):
    """Only the current user may read it. POSIX: mode bits. Windows: mode bits are ignored, so the folder's
    access list is replaced with one entry for this user (icacls); failure stops the run before keys are written."""
    if not WINDOWS:
        os.chmod(path, 0o700 if is_dir else 0o600)
        return
    user = os.environ.get("USERNAME")
    if not user:
        raise SystemExit("Refusing to start: cannot tell which Windows user should own the key files.")
    grant = f"{user}:(OI)(CI)F" if is_dir else f"{user}:F"
    r = subprocess.run(["icacls", path, "/inheritance:r", "/grant:r", grant], capture_output=True, text=True)  # nosec B603 B607
    if r.returncode != 0:
        raise SystemExit("Refusing to start: could not make the key folder private (icacls failed).")


def stop_signals():
    """Signals that should end a run like Ctrl-C: SIGTERM everywhere, SIGHUP (terminal closed) on macOS/Linux,
    SIGBREAK (Ctrl-Break, console closing) on Windows."""
    import signal
    names = ["SIGTERM", "SIGBREAK" if WINDOWS else "SIGHUP"]
    return [getattr(signal, n) for n in names if hasattr(signal, n)]


def kill_tree(pid):
    """Last resort when a polite stop did not end the warden: stop it and every unit it started."""
    if WINDOWS:
        subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True)  # nosec B603 B607
        return
    import signal
    try:
        os.killpg(os.getpgid(pid), signal.SIGKILL)
    except (ProcessLookupError, OSError):
        pass


def python_cmd():
    return "py" if WINDOWS else "python3"
