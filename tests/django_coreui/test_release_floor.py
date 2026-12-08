"""scripts/check_release_floor.py: publish.yml refuses to publish while the crud-views floor is below 1.0.0rc1."""

import os
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "check_release_floor.py"


def run(pyproject: Path) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(SCRIPT), str(pyproject)], capture_output=True, text=True)


@pytest.mark.parametrize(
    ("spec", "ok"),
    [
        ("django-crud-views>=0.30", False),
        ("django-crud-views (>=0.30)", False),
        ("django-crud-views>=1.0.0rc1", True),
        ("django-crud-views>=1.0.0", True),
        ("django-crud-views (>=1.0.0rc1)", True),
        ("django-crud-views>=1.0.0rc1,<2", True),
        ("django-crud-views", False),
    ],
)
def test_release_floor(tmp_path, spec, ok):
    pyproject = tmp_path / "pyproject.toml"
    pyproject.write_text(f'[project]\nname = "x"\ndependencies = ["django>=5.2", "{spec}"]\n')
    result = run(pyproject)
    assert result.returncode == (0 if ok else 1), result.stdout + result.stderr
    if not ok:
        assert "django-crud-views" in result.stdout + result.stderr


def test_missing_requirement_fails(tmp_path):
    pyproject = tmp_path / "pyproject.toml"
    pyproject.write_text('[project]\nname = "x"\ndependencies = ["django>=5.2"]\n')
    assert run(pyproject).returncode == 1


def test_repository_is_releasable():
    # django-crud-views 1.0.0rc1 is on PyPI: the floor is raised and nothing installs it from git.
    result = run(ROOT / "pyproject.toml")
    assert result.returncode == 0, result.stdout


GIT_LINE = "django-crud-views @ git+https://github.com/jacob-consulting/django-crud-views@main\n"


def releasable_project(tmp_path):
    pyproject = tmp_path / "pyproject.toml"
    pyproject.write_text('[project]\nname = "x"\ndependencies = ["django-crud-views>=1.0.0rc1"]\n')
    return pyproject


def test_git_install_in_noxfile_fails(tmp_path):
    # The floor is raised, but the matrix would still test crud-views' GitHub main, not what PyPI users install.
    pyproject = releasable_project(tmp_path)
    (tmp_path / "noxfile.py").write_text(f'CRUD_VIEWS = "{GIT_LINE.strip()}"\n')
    result = run(pyproject)
    assert result.returncode == 1
    assert "noxfile.py" in result.stdout


def test_git_install_in_demo_requirements_fails(tmp_path):
    pyproject = releasable_project(tmp_path)
    (tmp_path / "requirements").mkdir()
    (tmp_path / "requirements" / "demo.txt").write_text("gunicorn>=23\n" + GIT_LINE)
    result = run(pyproject)
    assert result.returncode == 1
    assert "demo.txt" in result.stdout


def test_released_dependency_files_pass(tmp_path):
    pyproject = releasable_project(tmp_path)
    (tmp_path / "noxfile.py").write_text("import nox\n")
    (tmp_path / "requirements").mkdir()
    (tmp_path / "requirements" / "demo.txt").write_text("gunicorn>=23\n")
    assert run(pyproject).returncode == 0


@pytest.mark.skipif(not os.environ.get("CI"), reason="enabling the sources locally is allowed; committing them is not")
def test_uv_sources_stay_commented_out():
    # [tool.uv.sources] points at sibling checkouts for unreleased upstream work. Committed uncommented, a fresh clone
    # without ../django-crud-views cannot `task setup`, while nox (--no-sources) and publishing stay green. CI checks
    # the committed file; locally the block may be on while working against an unreleased django-crud-views.
    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text())
    assert "sources" not in pyproject.get("tool", {}).get("uv", {}), "comment out [tool.uv.sources] before committing"
