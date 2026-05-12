from __future__ import annotations

from pathlib import Path

import pytest

from ci.run_ci import load_profiles


def write_config(tmp_path: Path, content: str) -> Path:
    config_path = tmp_path / "project-ci.yaml"
    config_path.write_text(content, encoding="utf-8")
    return config_path


def test_valid_config_loads_profiles(tmp_path: Path) -> None:
    config_path = write_config(
        tmp_path,
        """
profiles:
  quick:
    steps:
      - tool_versions
      - ruff_lint
  pr:
    steps:
      - tool_versions
      - python_tests
""",
    )

    assert load_profiles(config_path) == {
        "quick": ["tool_versions", "ruff_lint"],
        "pr": ["tool_versions", "python_tests"],
    }


def test_project_config_loads() -> None:
    config_path = Path(__file__).resolve().parents[1] / "project-ci.yaml"

    profiles = load_profiles(config_path)

    assert profiles["quick"] == [
        "tool_versions",
        "ruff_format_check",
        "ruff_lint",
        "python_unit_tests",
    ]
    assert profiles["pr"] == [
        "tool_versions",
        "cpp_configure",
        "cpp_build",
        "ruff_format_check",
        "ruff_lint",
        "python_tests",
    ]
    assert profiles["release-candidate"][-3:] == [
        "container_build",
        "container_smoke",
        "collect_container_artifacts",
    ]


def test_malformed_yaml_raises_useful_value_error(tmp_path: Path) -> None:
    config_path = write_config(
        tmp_path,
        """
profiles:
  quick:
    steps:
      - tool_versions
    [
""",
    )

    with pytest.raises(ValueError, match="must parse as YAML"):
        load_profiles(config_path)


def test_missing_profiles_raises(tmp_path: Path) -> None:
    config_path = write_config(tmp_path, "not_profiles: {}\n")

    with pytest.raises(ValueError, match="must contain 'profiles'"):
        load_profiles(config_path)


def test_profile_without_steps_raises(tmp_path: Path) -> None:
    config_path = write_config(
        tmp_path,
        """
profiles:
  quick: {}
""",
    )

    with pytest.raises(ValueError, match="profile 'quick' must contain 'steps'"):
        load_profiles(config_path)


def test_steps_not_a_list_raises(tmp_path: Path) -> None:
    config_path = write_config(
        tmp_path,
        """
profiles:
  quick:
    steps: tool_versions
""",
    )

    with pytest.raises(ValueError, match="profile 'quick' steps must be a list"):
        load_profiles(config_path)


def test_non_string_step_raises(tmp_path: Path) -> None:
    config_path = write_config(
        tmp_path,
        """
profiles:
  quick:
    steps:
      - tool_versions
      - 42
""",
    )

    with pytest.raises(ValueError, match="profile 'quick' step 1 must be a string"):
        load_profiles(config_path)


def test_unknown_step_raises(tmp_path: Path) -> None:
    config_path = write_config(
        tmp_path,
        """
profiles:
  quick:
    steps:
      - tool_versions
      - no_such_step
""",
    )

    with pytest.raises(ValueError, match="profile 'quick' step 'no_such_step' is not registered"):
        load_profiles(config_path)
