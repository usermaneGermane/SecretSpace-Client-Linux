"""The .deb layout, built from a fake wheel so no network or dpkg is needed.
CI builds and installs the real package in the `deb` job."""

import os
import sys
import zipfile

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))), "sourceFiles"))

import build_deb  # noqa: E402
import version  # noqa: E402


@pytest.fixture
def wheel(tmp_path):
    path = tmp_path / "fakelib-1.0-py3-none-any.whl"
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("fakelib/__init__.py", "X = 1\n")
        z.writestr("fakelib-1.0.dist-info/LICENSE", "fake\n")
    return str(path)


@pytest.fixture
def tree(tmp_path, wheel):
    return build_deb.stage(str(tmp_path / "tree"), "9.8.7", [wheel],
                           pins=[("fakelib", "1.0")])


def read(tree, *parts):
    with open(os.path.join(tree, *parts), encoding="utf-8") as f:
        return f.read()


def test_version_comes_from_version_py():
    assert build_deb.read_version() == version.__version__


@pytest.mark.parametrize("app, deb", [("0.9.0", "0.9.0"),
                                      ("1.0.0-alpha.1", "1.0.0~alpha.1"),
                                      ("1.0.0", "1.0.0")])
def test_deb_version(app, deb):
    assert build_deb.deb_version(app) == deb


@pytest.mark.skipif(not __import__("shutil").which("dpkg"), reason="needs dpkg")
def test_dpkg_orders_a_test_version_between_releases():
    import subprocess
    alpha = build_deb.deb_version("1.0.0-alpha.1")
    for op, other in (("gt", "0.9.0"), ("lt", "1.0.0"),
                      ("lt", build_deb.deb_version("1.0.0-alpha.2"))):
        assert subprocess.run(["dpkg", "--compare-versions", alpha, op,
                               other]).returncode == 0, (op, other)


def test_vendored_pins_are_exact():
    pins = dict(build_deb.vendored())
    assert set(pins) == {"customtkinter", "darkdetect", "packaging",
                         "kyber-py", "dilithium-py"}
    assert all(v and v[0].isdigit() for v in pins.values())


def test_every_vendored_wheel_is_pinned_by_hash():
    """pip --require-hashes refuses a line without one; this says which."""
    with open(build_deb.VENDOR_FILE, encoding="utf-8") as f:
        lines = [line.split("#", 1)[0].strip() for line in f]
    pinned = [line for line in lines if line]
    assert len(pinned) == len(build_deb.vendored())
    for line in pinned:
        hashes = [part for part in line.split() if part.startswith("--hash=")]
        assert len(hashes) == 1, line
        digest = hashes[0].split("sha256:", 1)[1]
        assert len(digest) == 64 and int(digest, 16) >= 0, line


def test_the_post_quantum_fallback_is_bundled():
    """Ubuntu's python3-cryptography (3.4 on 22.04, 41 on 24.04) has no
    ML-KEM / ML-DSA: the package brings kyber-py and dilithium-py, the same
    versions that running from source installs (requirements.txt)."""
    pins = dict(build_deb.vendored())
    assert (pins["kyber-py"], pins["dilithium-py"]) == ("1.2.0", "1.5.1")
    with open(os.path.join(build_deb.ROOT, "requirements.txt"), encoding="utf-8") as f:
        # Without comments and without "; sys_platform == ..." conditions.
        lines = [line.split("#", 1)[0].split(";", 1)[0].strip() for line in f]
    wanted = dict(line.split("==") for line in lines if "==" in line)
    assert wanted == {"kyber-py": pins["kyber-py"],
                      "dilithium-py": pins["dilithium-py"]}
    with open(os.path.join(build_deb.SOURCE_DIR, "pq_fallback.py"), encoding="utf-8") as f:
        text = f.read()
    assert "from kyber_py.ml_kem import ML_KEM_768" in text
    assert "from dilithium_py.ml_dsa import ML_DSA_65" in text


def test_the_fallback_module_goes_into_the_package(tree):
    src = os.path.join(tree, "usr", "lib", "secretspace", "sourceFiles")
    assert {"pq_fallback.py", "account_crypto.py"} <= set(os.listdir(src))


def test_program_without_its_tests(tree):
    src = os.path.join(tree, "usr", "lib", "secretspace", "sourceFiles")
    names = set(os.listdir(src))
    assert {"gui.py", "vault.py", "version.py", "SecretSpace-logo.png"} <= names
    assert "tests" not in names and "__pycache__" not in names


def test_installed_marker_moves_data_to_home(tree):
    # vault.is_installed() looks for this file next to sourceFiles/.
    assert os.path.isfile(os.path.join(tree, "usr", "lib", "secretspace", "installed"))


def test_wheels_unpacked_into_lib(tree):
    lib = os.path.join(tree, "usr", "lib", "secretspace", "lib")
    assert os.path.isfile(os.path.join(lib, "fakelib", "__init__.py"))
    assert os.path.isfile(os.path.join(lib, "fakelib-1.0.dist-info", "LICENSE"))


def test_launcher_runs_isolated_python(tree):
    text = read(tree, "usr", "bin", "secretspace")
    assert text.startswith("#!/bin/sh\n")
    assert 'exec /usr/bin/python3 -I /usr/lib/secretspace/secretspace.py "$@"' in text
    cli = read(tree, "usr", "bin", "secretspace-cli")
    assert 'exec /usr/bin/python3 -I /usr/lib/secretspace/secretspace.py --cli "$@"' \
        in cli
    assert os.path.isfile(os.path.join(tree, "usr", "lib", "secretspace", "secretspace.py"))


def test_desktop_entry_and_icon(tree):
    entry = read(tree, "usr", "share", "applications", "secretspace.desktop")
    assert "Exec=secretspace\n" in entry and "Icon=secretspace\n" in entry
    assert "StartupWMClass=secretspace\n" in entry
    # The window must carry that class, or the dock cannot tie the running
    # app to this entry (it did not until 2.3.1: Tk's default is "tk").
    import gui
    assert f"StartupWMClass={gui.WM_CLASS}\n" in entry
    for size in build_deb.ICON_SIZES:
        path = os.path.join(tree, "usr", "share", "icons", "hicolor",
                            f"{size}x{size}", "apps", "secretspace.png")
        assert os.path.isfile(path), size
        with open(path, "rb") as f:                 # a PNG of that size
            head = f.read(24)
        assert head[:8] == b"\x89PNG\r\n\x1a\n"
        assert int.from_bytes(head[16:20], "big") == size


def test_the_icons_are_what_make_icons_draws():
    sys.path.insert(0, os.path.join(os.path.dirname(build_deb.HERE), "tools"))
    import make_icons
    assert make_icons.SIZES == build_deb.ICON_SIZES
    assert os.path.isfile(make_icons.WINDOW_ICON)


def test_control_file(tree):
    text = read(tree, "DEBIAN", "control")
    fields = dict(line.split(": ", 1) for line in text.splitlines()
                  if line and not line.startswith(" "))
    assert fields["Package"] == "secretspace"
    # Upgrading from the passman package (before the rename) replaces it.
    for field in ("Conflicts", "Replaces", "Provides"):
        assert fields[field] == "passman"
    assert fields["Version"] == "9.8.7"
    assert fields["Architecture"] == "all"
    assert int(fields["Installed-Size"]) > 0
    for dep in ("python3-tk", "python3-cryptography", "python3-argon2",
                "python3-secretstorage", "python3-pil.imagetk"):
        assert dep in fields["Depends"]
    assert text.endswith("\n")


def test_maintainer_scripts_compile_and_clean(tree):
    assert "py3compile -p secretspace /usr/lib/secretspace" in read(tree, "DEBIAN", "postinst")
    assert "py3clean -p secretspace" in read(tree, "DEBIAN", "prerm")


def test_the_typeface_travels_with_its_licence(tree):
    src = os.path.join(tree, "usr", "lib", "secretspace", "sourceFiles")
    assert {"Manrope-Regular.ttf", "Manrope-Bold.ttf",
            "Manrope-OFL.txt"} <= set(os.listdir(src))
    text = read(tree, "usr", "share", "doc", "secretspace", "copyright")
    assert "OFL-1.1" in text and "GPL-3.0-only" in text
    assert "No licence has been granted" not in text


def test_the_public_suffix_list_travels_with_its_notice(tree):
    """Without it a login of one site under github.io or co.uk could not be
    told from its neighbour's (site_match)."""
    path = ("usr", "lib", "secretspace", "sourceFiles",
            "public_suffix_list.dat")
    text = read(tree, *path)
    assert "Mozilla Public" in text.splitlines()[0]
    assert "\ngithub.io\n" in text and "\nco.uk\n" in text
    about = read(tree, "usr", "share", "doc", "secretspace", "copyright")
    assert "/".join(path) in about and "License: MPL-2.0" in about


def test_copyright_lists_bundled_libraries(tree):
    assert "fakelib 1.0" in read(tree, "usr", "share", "doc", "secretspace", "copyright")


def test_browser_autofill_host_manifests(tree):
    import json
    for path, kind in build_deb.BROWSER_MANIFESTS:
        found = json.loads(read(tree, *path.lstrip("/").split("/")))
        assert found["name"] == build_deb.HOST_NAME == os.path.basename(path)[:-5]
        assert found["path"] == "/usr/bin/secretspace-cli"
        assert ("allowed_extensions" in found) == (kind == "firefox")
        assert ("allowed_origins" in found) == (kind == "chromium")
        if kind == "chromium":
            assert found["allowed_origins"] == [
                "chrome-extension://jkeciohlhokpbbenpjfkdliecelbapfm/",
                "chrome-extension://nmgbfjeaalhmapaagdhcfhjodihjmohh/",
                "chrome-extension://eccjkmopnhafabfccclmionmdfmaelec/"]


def test_generated_files_use_lf(tree):
    for parts in (("usr", "bin", "secretspace"), ("DEBIAN", "control"), ("DEBIAN", "prerm")):
        with open(os.path.join(tree, *parts), "rb") as f:
            assert b"\r" not in f.read()


@pytest.mark.skipif(os.name == "nt", reason="POSIX file modes")
def test_file_modes(tree):
    def mode(*parts):
        return os.stat(os.path.join(tree, *parts)).st_mode & 0o777

    assert mode("usr", "bin", "secretspace") == 0o755
    assert mode("DEBIAN", "postinst") == 0o755
    assert mode("usr", "lib", "secretspace", "sourceFiles", "gui.py") == 0o644
    assert mode("usr", "lib", "secretspace") == 0o755


def test_refuses_compiled_wheels(tmp_path, monkeypatch):
    dest = tmp_path / "wheels"
    dest.mkdir()
    (dest / "native-1.0-cp312-cp312-linux_x86_64.whl").write_bytes(b"")
    monkeypatch.setattr(build_deb.subprocess, "run", lambda *a, **k: None)
    with pytest.raises(SystemExit, match="not a pure-Python wheel"):
        build_deb.fetch_wheels(str(dest))
