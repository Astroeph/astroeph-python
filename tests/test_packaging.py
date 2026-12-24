"""What ends up in the wheel and in the source package."""

import platform
import runpy
import shutil
import subprocess
import sys
import tarfile
import zipfile
from pathlib import Path

import pytest

setuptools = pytest.importorskip("setuptools", minversion="77")

ROOT = Path(__file__).resolve().parent.parent
LIBRARY = {"win32": "astroeph.dll", "darwin": "libastroeph.dylib"}.get(
    sys.platform, "libastroeph.so"
)


@pytest.fixture
def copy(tmp_path):
    skip = shutil.ignore_patterns("__pycache__", "*.so", "*.dylib", "*.dll", "*.egg-info")
    shutil.copytree(ROOT / "src", tmp_path / "src", ignore=skip)
    for name in ("setup.py", "pyproject.toml", "MANIFEST.in", "README.md", "LICENSE",
                 "COMMERCIAL.md", "NOTICE", "THIRD_PARTY_NOTICES.txt"):  # fmt: skip
        shutil.copy(ROOT / name, tmp_path)
    return tmp_path


def run(folder, command):
    return subprocess.run(
        [sys.executable, "setup.py", "-q", command], cwd=folder, capture_output=True, text=True
    )


def test_no_wheel_without_the_library(copy):
    done = run(copy, "bdist_wheel")
    assert done.returncode != 0 and "tools/build.sh" in done.stderr
    assert not list(copy.glob("dist/*.whl"))


def test_the_library_is_in_the_wheel_but_not_in_the_source(copy):
    (copy / "src/astroeph" / LIBRARY).write_bytes(b"library")
    for command in ("bdist_wheel", "sdist"):
        done = run(copy, command)
        assert done.returncode == 0, done.stderr
    [wheel] = copy.glob("dist/*.whl")
    assert f"astroeph/{LIBRARY}" in zipfile.ZipFile(wheel).namelist()
    [source] = copy.glob("dist/*.tar.gz")
    names = [Path(n).name for n in tarfile.open(source).getnames()]
    assert "engine.py" in names and LIBRARY not in names

    other = "astroeph.dll" if LIBRARY != "astroeph.dll" else "libastroeph.so"
    (copy / "src/astroeph" / other).write_bytes(b"of another system")
    assert run(copy, "bdist_wheel").returncode != 0


@pytest.mark.parametrize(
    "machine, name", [("arm64", "macosx_11_0_arm64"), ("x86_64", "macosx_10_12_x86_64")]
)
def test_a_wheel_for_macs_names_one_processor(monkeypatch, machine, name):
    monkeypatch.setattr(setuptools, "setup", lambda **_: None)
    monkeypatch.delenv("WHEEL_PLATFORM", raising=False)
    wheel_platform = runpy.run_path(str(ROOT / "setup.py"))["wheel_platform"]
    monkeypatch.setattr(sys, "platform", "darwin")
    monkeypatch.setattr(platform, "machine", lambda: machine)
    assert wheel_platform("macosx_10_15_universal2") == name
    monkeypatch.setenv("WHEEL_PLATFORM", "something")
    assert wheel_platform("macosx_10_15_universal2") == "something"
