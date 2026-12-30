# SPDX-License-Identifier: GPL-3.0-or-later
"""Choutes Proton's settings: Direct3D on OpenGL where this GPU cannot run DXVK.

Proton reads user_settings from this file before each game; a key the
game's launch options already set (PROTON_USE_WINED3D=0 %command%) wins.

DXVK 3.1 skips GPUs that lack a feature it requires (an Intel HD Graphics
5500 has no descriptor indexing): with no GPU left the game does not start.
choutes-wine-gpu (Choutes WinLayer) knows which GPUs those are. Proton runs
inside Steam's runtime, where /opt/choutes-wine is out of reach, so this reads
the answer choutes-wine-gpu kept in ~/.cache/choutes/winlayer-gpu (the home is
shared with the runtime; choutes-proton-setup asks it at every sign-in) and
asks choutes-wine-gpu itself when it can be reached. direct3d=vulkan or
opengl in ~/.config/choutes/windows.conf, or CHOUTES_WINDOWS_DIRECT3D, wins.

Choutes Wine runs Direct3D 8 to 11 on DXVK-Sarek where only it can start
(choutes-wine-gpu says PROTON_DXVK_SAREK=1, or direct3d=sarek). Choutes Proton
does not carry DXVK-Sarek yet, so those GPUs draw with OpenGL here.
"""
import os
import subprocess

PROBES = ("/opt/choutes-wine/bin/choutes-wine-gpu", "/run/host/opt/choutes-wine/bin/choutes-wine-gpu")
CACHE_HEADER = "choutes-winlayer-gpu "


def _home(var, default):
    value = os.environ.get(var, "")
    return value if value.startswith("/") else os.path.join(os.path.expanduser("~"), default)


def _choice():
    """vulkan, opengl or "" from the environment or windows.conf."""
    word = os.environ.get("CHOUTES_WINDOWS_DIRECT3D", "")
    if word in ("vulkan", "sarek", "opengl"):
        return word
    word = ""
    try:
        with open(os.path.join(_home("XDG_CONFIG_HOME", ".config"), "choutes", "windows.conf")) as f:
            for line in f:
                key, eq, value = line.strip().partition("=")
                if eq and key.strip() == "direct3d" and value.strip() in ("vulkan", "sarek", "opengl", "auto"):
                    word = value.strip()
    except OSError:
        pass
    return "" if word == "auto" else word


def _asked():
    """True or False from choutes-wine-gpu --proton, None when out of reach."""
    for probe in PROBES:
        if not os.access(probe, os.X_OK):
            continue
        try:
            done = subprocess.run([probe, "--proton"], capture_output=True, text=True, timeout=20)
        except (OSError, subprocess.SubprocessError):
            continue
        if done.returncode in (0, 1):
            words = done.stdout.split()
            return "PROTON_USE_WINED3D=1" in words or "PROTON_DXVK_SAREK=1" in words
    return None


def _kept():
    """True when the kept answer says DXVK cannot run here."""
    try:
        with open(os.path.join(_home("XDG_CACHE_HOME", ".cache"), "choutes", "winlayer-gpu")) as f:
            lines = f.read().splitlines()
    except OSError:
        return False
    return len(lines) > 1 and lines[0].startswith(CACHE_HEADER) and lines[1].split()[:1] == ["0"]


def opengl():
    choice = _choice()
    if choice:
        return choice != "vulkan"
    asked = _asked()
    return _kept() if asked is None else asked


user_settings = {"PROTON_USE_WINED3D": "1"} if opengl() else {}
