"""Choutes Proton: GE-Proton built by Choutes, named for Steam, offered in both
Steams and set as their default for Windows games when nobody chose."""
import hashlib
import importlib.machinery
import importlib.util
import os
import pathlib
import shutil
import subprocess
import tarfile

import pytest

HERE = pathlib.Path(__file__).resolve().parent.parent
CHOUTES = HERE / "choutes"

TEMPLATE = '''"compatibilitytools"
{
  "compat_tools"
  {
    "choutes-proton" // Internal name of this tool
    {
      "install_path" "."

      // For this template, we're going to substitute the display_name key in here, e.g.:
      "display_name" "choutes-proton"

      "from_oslist"  "windows"
      "to_oslist"    "linux"
    }
  }
}
'''

CONFIG = '''"InstallConfigStore"
{
\t"Software"
\t{
\t\t"Valve"
\t\t{
\t\t\t"Steam"
\t\t\t{
\t\t\t\t"AutoUpdateWindowEnabled"\t\t"0"
\t\t\t\t"CompatToolMapping"
\t\t\t\t{
\t\t\t\t\t"391540"
\t\t\t\t\t{
\t\t\t\t\t\t"name"\t\t"proton_9"
\t\t\t\t\t\t"config"\t\t""
\t\t\t\t\t\t"priority"\t\t"250"
\t\t\t\t\t}
\t\t\t\t}
\t\t\t\t"SurveyDate"\t\t"2026-11-25"
\t\t\t}
\t\t}
\t}
\t"Music"
\t{
\t\t"CrawlSteamInstallFolders"\t\t"1"
\t}
}
'''


def load_default():
    loader = importlib.machinery.SourceFileLoader("rpd", str(CHOUTES / "choutes-proton-default"))
    spec = importlib.util.spec_from_loader("rpd", loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod


rpd = load_default()


def make_tool(where, bridge=True, version="1764100000 choutes-proton\n"):
    where.mkdir(parents=True, exist_ok=True)
    (where / "compatibilitytool.vdf").write_text(TEMPLATE.replace('"choutes-proton"\n', '"Choutes Proton"\n'))
    (where / "proton").write_text("#!/usr/bin/env python3\n")
    (where / "proton").chmod(0o755)
    (where / "version").write_text(version)
    if bridge:
        b = where / rpd.BRIDGE
        b.parent.mkdir(parents=True)
        b.write_bytes(b"MZ")
    return where


def mapping(text):
    steam = rpd.parse(text).get("InstallConfigStore").get("Software").get("Valve").get("Steam")
    return steam.get("CompatToolMapping")


def run_default(home, proc, tool, *args):
    env = dict(os.environ, HOME=str(home), CHOUTES_PROC=str(proc), CHOUTES_PROTON_SRC=str(tool))
    return subprocess.run([str(CHOUTES / "choutes-proton-default"), *args], env=env,
                          capture_output=True, text=True, timeout=60)


@pytest.fixture
def world(tmp_path):
    home = tmp_path / "home"
    proc = tmp_path / "proc"
    proc.mkdir()
    tool = make_tool(tmp_path / "system" / "choutes-proton")
    apt = home / ".local/share/Steam"
    (apt / "config").mkdir(parents=True)
    (apt / "config/config.vdf").write_text(CONFIG)
    return home, proc, tool, apt


# ---- the name ------------------------------------------------------------
def test_the_build_is_named_choutes_proton_for_steam(tmp_path):
    (tmp_path / "compatibilitytool.vdf").write_text(TEMPLATE)
    subprocess.run(["sh", str(CHOUTES / "choutes-proton-name"), str(tmp_path)], check=True)
    out = (tmp_path / "compatibilitytool.vdf").read_text()
    assert '"display_name" "Choutes Proton"' in out
    # the name Steam remembers games by stays choutes-proton
    assert rpd.tool_name(str(tmp_path / "compatibilitytool.vdf")) == ["choutes-proton"]
    assert out.replace('"Choutes Proton"', '"choutes-proton"') == TEMPLATE


def test_another_tool_is_not_renamed(tmp_path):
    (tmp_path / "compatibilitytool.vdf").write_text(TEMPLATE.replace("choutes-proton", "GE-Proton11-14"))
    r = subprocess.run(["sh", str(CHOUTES / "choutes-proton-name"), str(tmp_path)], capture_output=True)
    assert r.returncode != 0


# ---- the archives --------------------------------------------------------
def test_only_the_pinned_archives_are_packaged(tmp_path):
    shutil.copy(HERE / "build-ge.sh", tmp_path)
    shutil.copy(HERE / "ge-version.txt", tmp_path)
    up = tmp_path / "up"
    up.mkdir()
    for n in ("choutes-proton.tar.gz", "choutes-proton-licenses.tar.gz"):
        (up / n).write_bytes(n.encode())
    (tmp_path / "upstream.sha512").write_text("".join(
        "%s  %s\n" % (hashlib.sha512((up / n).read_bytes()).hexdigest(), n)
        for n in ("choutes-proton.tar.gz", "choutes-proton-licenses.tar.gz")))
    check = lambda: subprocess.run(["sh", str(tmp_path / "build-ge.sh"), "check", str(up)],
                                   capture_output=True).returncode
    assert check() == 0
    (up / "choutes-proton.tar.gz").write_bytes(b"other")
    assert check() != 0


def test_the_pinned_archives_are_this_build():
    lines = (HERE / "upstream.sha512").read_text().split("\n")
    names = sorted(l.split()[1] for l in lines if l.strip())
    assert names == ["choutes-proton-licenses.tar.gz", "choutes-proton.tar.gz"]
    ver = (HERE / "ge-version.txt").read_text()
    assert "tag=GE-Proton" in ver and "commit=" in ver


def test_the_package_keeps_the_tool_as_built_and_ships_the_licences():
    pkgbuild = (HERE / "packaging/PKGBUILD").read_text()
    for opt in ("!strip", "!debug"):
        assert opt in pkgbuild  # nothing done to the binaries
    assert "build-ge.sh check" in pkgbuild
    assert "choutes-proton-licenses.tar.gz" in pkgbuild and "usr/share/licenses/choutes-proton" in pkgbuild


# ---- Steam's default -----------------------------------------------------
def test_nobody_chose_so_choutes_proton_becomes_the_default(world):
    home, proc, tool, apt = world
    r = run_default(home, proc, tool)
    assert r.returncode == 0, r.stderr
    text = (apt / "config/config.vdf").read_text()
    zero = mapping(text).get("0")
    assert zero.get("name") == "choutes-proton" and zero.get("priority") == "75"
    # the game set one by one keeps its tool, and nothing else moved
    assert mapping(text).get("391540").get("name") == "proton_9"
    assert text.replace(rpd.block_text("0", [("name", "choutes-proton"), ("config", ""), ("priority", "75")],
                                       "\t\t\t\t\t"), "") == CONFIG
    assert (apt / "config" / rpd.MARK).exists()


def test_a_tool_the_person_chose_is_kept(world):
    home, proc, tool, apt = world
    chosen = CONFIG.replace('\t\t\t\t\t"391540"', '\t\t\t\t\t"0"\n\t\t\t\t\t{\n\t\t\t\t\t\t"name"\t\t"proton_experimental"'
                            '\n\t\t\t\t\t\t"config"\t\t""\n\t\t\t\t\t\t"priority"\t\t"75"\n\t\t\t\t\t}\n\t\t\t\t\t"391540"')
    (apt / "config/config.vdf").write_text(chosen)
    run_default(home, proc, tool)
    assert (apt / "config/config.vdf").read_text() == chosen


def test_turning_it_off_in_steam_is_final(world):
    home, proc, tool, apt = world
    run_default(home, proc, tool)
    (apt / "config/config.vdf").write_text(CONFIG)  # Steam Play turned off again
    run_default(home, proc, tool)
    assert (apt / "config/config.vdf").read_text() == CONFIG


def test_the_old_launcher_never_becomes_the_default(world):
    home, proc, tool, apt = world
    shutil.rmtree(tool / "files")  # no Steam bridge: the choutes-wine launcher
    run_default(home, proc, tool)
    assert (apt / "config/config.vdf").read_text() == CONFIG
    assert not (apt / "config" / rpd.MARK).exists()


def test_nothing_is_written_while_steam_is_open(world):
    home, proc, tool, apt = world
    p = proc / "4242"
    p.mkdir()
    (p / "comm").write_text("steamwebhelper\n")
    r = run_default(home, proc, tool)
    assert r.returncode == 0 and "Steam is open" in r.stderr
    assert (apt / "config/config.vdf").read_text() == CONFIG


def test_a_config_without_steam_s_section_gets_one(world):
    home, proc, tool, apt = world
    bare = '"InstallConfigStore"\n{\n\t"Software"\n\t{\n\t\t"Valve"\n\t\t{\n\t\t}\n\t}\n}\n'
    (apt / "config/config.vdf").write_text(bare)
    run_default(home, proc, tool)
    assert mapping((apt / "config/config.vdf").read_text()).get("0").get("name") == "choutes-proton"
    (apt / "config/config.vdf").write_text('"InstallConfigStore"\n{\n}\n')
    (apt / "config" / rpd.MARK).unlink()
    run_default(home, proc, tool)
    assert mapping((apt / "config/config.vdf").read_text()).get("0").get("name") == "choutes-proton"


def test_a_config_it_does_not_understand_is_left_alone(world):
    home, proc, tool, apt = world
    (apt / "config/config.vdf").write_text('"InstallConfigStore"\n{\n\t"Software"\n')
    run_default(home, proc, tool)
    assert (apt / "config/config.vdf").read_text() == '"InstallConfigStore"\n{\n\t"Software"\n'


def test_steam_found_through_its_dot_steam_link(tmp_path):
    # ~/.steam/steam points at the folder Steam really lives in
    home, proc = tmp_path / "home", tmp_path / "proc"
    proc.mkdir()
    tool = make_tool(tmp_path / "system" / "choutes-proton")
    real = home / ".local/share/Steam"
    (home / ".steam").mkdir(parents=True)
    (real / "config").mkdir(parents=True)
    (real / "config/config.vdf").write_text(CONFIG)
    (home / ".steam/steam").symlink_to(real)
    run_default(home, proc, tool)
    assert mapping((real / "config/config.vdf").read_text()).get("0").get("name") == "choutes-proton"


def test_the_store_s_steam_gets_it_with_its_own_copy(world):
    home, proc, tool, apt = world
    fp = home / ".var/app/com.valvesoftware.Steam/data/Steam"
    (fp / "config").mkdir(parents=True)
    (fp / "config/config.vdf").write_text(CONFIG)
    run_default(home, proc, tool)
    assert (fp / "config/config.vdf").read_text() == CONFIG  # no copy there yet
    make_tool(fp / "compatibilitytools.d/choutes-proton")
    run_default(home, proc, tool)
    assert mapping((fp / "config/config.vdf").read_text()).get("0").get("name") == "choutes-proton"


# ---- the Store's Steam: the copy -----------------------------------------
@pytest.fixture
def flatpak(tmp_path):
    bin_ = tmp_path / "bin"
    bin_.mkdir()
    log = tmp_path / "flatpak.log"
    (bin_ / "flatpak").write_text('#!/bin/sh\necho "$*" >> %s\n[ "$1" = info ] && exit "${FAKE_NO_STEAM:-0}"\nexit 0\n' % log)
    (bin_ / "flatpak").chmod(0o755)
    return bin_, log


def run_setup(home, tool, bin_, *args, **env):
    e = dict(os.environ, HOME=str(home), CHOUTES_PROTON_SRC=str(tool), PATH="%s:%s" % (bin_, os.environ["PATH"]), **env)
    return subprocess.run(["sh", str(CHOUTES / "choutes-proton-setup"), *args], env=e, capture_output=True, text=True)


def test_setup_copies_the_whole_tool_where_the_store_s_steam_looks(tmp_path, flatpak):
    bin_, log = flatpak
    home = tmp_path / "home"
    tool = make_tool(tmp_path / "system/choutes-proton")
    assert run_setup(home, tool, bin_).returncode == 0
    dest = home / ".var/app/com.valvesoftware.Steam/data/Steam/compatibilitytools.d/choutes-proton"
    assert (dest / rpd.BRIDGE).is_file() and os.access(dest / "proton", os.X_OK)
    assert "talk-name" not in log.read_text()  # it runs in the sandbox, nothing to ask for
    # a new build from Choutes Update is copied again, the same one is not
    (dest / "marker").write_text("x")
    run_setup(home, tool, bin_)
    assert (dest / "marker").exists()
    (tool / "version").write_text("1765000000 choutes-proton\n")
    run_setup(home, tool, bin_)
    assert not (dest / "marker").exists() and (dest / "version").read_text().startswith("1765")


def test_setup_takes_away_what_the_first_launcher_set_up(tmp_path, flatpak):
    bin_, log = flatpak
    home = tmp_path / "home"
    tool = make_tool(tmp_path / "system/choutes-proton")
    old = home / ".var/app/com.valvesoftware.Steam/.local/share/Steam/compatibilitytools.d"
    (old / "choutes-proton").mkdir(parents=True)
    (old / "choutes-proton/proton").write_text("old")
    (old / ".choutes-proton-override").write_text("")
    run_setup(home, tool, bin_)
    assert not (old / "choutes-proton").exists() and not (old / ".choutes-proton-override").exists()
    assert "--no-talk-name=org.freedesktop.Flatpak" in log.read_text()


def test_setup_does_nothing_without_the_store_s_steam(tmp_path, flatpak):
    bin_, log = flatpak
    home = tmp_path / "home"
    tool = make_tool(tmp_path / "system/choutes-proton")
    run_setup(home, tool, bin_, FAKE_NO_STEAM="1")
    assert not (home / ".var").exists()


def test_units_run_both_steps_and_watch_both_steams():
    path = (CHOUTES / "choutes-proton-default.path").read_text()
    assert "%h/.local/share/Steam/config/config.vdf" in path
    assert "%h/.var/app/com.valvesoftware.Steam/data/Steam/config/config.vdf" in path
    for unit in ("choutes-proton-setup.service", "choutes-proton-default.service"):
        text = (CHOUTES / unit).read_text()
        assert "choutes-proton-setup" in text and "choutes-proton-default --wait" in text


# ---- Direct3D on OpenGL where DXVK cannot run (user_settings.py) -----

def load_settings(monkeypatch, home, probes=()):
    monkeypatch.setenv("HOME", str(home))
    for var in ("XDG_CACHE_HOME", "XDG_CONFIG_HOME", "CHOUTES_WINDOWS_DIRECT3D"):
        monkeypatch.delenv(var, raising=False)
    spec = importlib.util.spec_from_file_location("user_settings_under_test", CHOUTES / "user_settings.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.PROBES = tuple(str(p) for p in probes)
    module.user_settings = {"PROTON_USE_WINED3D": "1"} if module.opengl() else {}
    return module.user_settings


def kept(home, dxvk):
    cache = home / ".cache" / "choutes"
    cache.mkdir(parents=True, exist_ok=True)
    (cache / "winlayer-gpu").write_text(
        "choutes-winlayer-gpu 3 0123456789abcdef\n%d 0 0\nIntel(R) HD Graphics 5500\n%s\n-\n"
        % (dxvk, "" if dxvk else "descriptorIndexing"))


def test_proton_draws_with_opengl_where_dxvk_cannot_run(tmp_path, monkeypatch):
    kept(tmp_path, dxvk=0)
    assert load_settings(monkeypatch, tmp_path) == {"PROTON_USE_WINED3D": "1"}


def test_proton_keeps_dxvk_where_it_runs_or_nothing_is_known(tmp_path, monkeypatch):
    assert load_settings(monkeypatch, tmp_path) == {}
    kept(tmp_path, dxvk=1)
    assert load_settings(monkeypatch, tmp_path) == {}


def test_the_probe_wins_over_the_kept_answer_when_it_can_be_reached(tmp_path, monkeypatch):
    kept(tmp_path, dxvk=1)
    probe = tmp_path / "choutes-wine-gpu"
    probe.write_text("#!/bin/sh\n[ \"$1\" = --proton ] && echo PROTON_USE_WINED3D=1\nexit 1\n")
    probe.chmod(0o755)
    assert load_settings(monkeypatch, tmp_path, [probe]) == {"PROTON_USE_WINED3D": "1"}


def test_a_gpu_only_dxvk_sarek_runs_on_draws_with_opengl(tmp_path, monkeypatch):
    probe = tmp_path / "choutes-wine-gpu"
    probe.write_text("#!/bin/sh\n[ \"$1\" = --proton ] && echo PROTON_DXVK_SAREK=1\nexit 1\n")
    probe.chmod(0o755)
    assert load_settings(monkeypatch, tmp_path, [probe]) == {"PROTON_USE_WINED3D": "1"}


def test_the_person_s_choice_wins(tmp_path, monkeypatch):
    kept(tmp_path, dxvk=0)
    conf = tmp_path / ".config" / "choutes"
    conf.mkdir(parents=True)
    (conf / "windows.conf").write_text("debug=off\ndirect3d=vulkan\n")
    assert load_settings(monkeypatch, tmp_path) == {}
    (conf / "windows.conf").write_text("direct3d=auto\n")
    assert load_settings(monkeypatch, tmp_path) == {"PROTON_USE_WINED3D": "1"}
    kept(tmp_path, dxvk=1)
    (conf / "windows.conf").write_text("direct3d=sarek\n")
    assert load_settings(monkeypatch, tmp_path) == {"PROTON_USE_WINED3D": "1"}


def test_the_package_puts_it_next_to_proton_and_setup_warms_the_answer():
    pkgbuild = (HERE / "packaging" / "PKGBUILD").read_text()
    assert 'choutes/user_settings.py" "${tools}/choutes-proton/user_settings.py"' in pkgbuild
    setup = (CHOUTES / "choutes-proton-setup").read_text()
    assert "/opt/choutes-wine/bin/choutes-wine-gpu" in setup
    warm = setup.index('"$gpu" --proton')
    assert warm < setup.index("flatpak info"), "asked even without the Store's Steam"
