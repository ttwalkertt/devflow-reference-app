#!/usr/bin/env python3
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = REPO_ROOT / "ci" / "project-ci.yaml"
ARTIFACTS_DIR = REPO_ROOT / "artifacts"
LOGS_DIR = ARTIFACTS_DIR / "logs"
RELEASE_DIR = ARTIFACTS_DIR / "release"
BUILD_DIR = REPO_ROOT / "build" / "cpp"
CPP_EXE = BUILD_DIR / "hello_world"
DEVCONTAINER_MARKER = "DEVFLOW_IN_DEVCONTAINER"


@dataclass
class Context:
    profile: str
    log_path: Path

    def log(self, message: str) -> None:
        timestamp = datetime.now(UTC).isoformat(timespec="seconds")
        line = f"[{timestamp}] {message}"
        print(line)
        with self.log_path.open("a", encoding="utf-8") as log_file:
            log_file.write(line + "\n")


def load_profiles(config_path: Path) -> dict[str, list[str]]:
    profiles: dict[str, list[str]] = {}
    current_profile: str | None = None
    in_steps = False

    for raw_line in config_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.rstrip()
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if line.startswith("  ") and not line.startswith("    ") and stripped.endswith(":"):
            current_profile = stripped.removesuffix(":")
            profiles[current_profile] = []
            in_steps = False
            continue
        if current_profile and line.startswith("    ") and stripped == "steps:":
            in_steps = True
            continue
        if current_profile and in_steps and line.startswith("      - "):
            profiles[current_profile].append(stripped.removeprefix("- "))

    if not profiles:
        raise ValueError(f"No profiles found in {config_path}")
    return profiles


def run_command(
    ctx: Context,
    command: list[str],
    *,
    cwd: Path = REPO_ROOT,
    env: dict[str, str] | None = None,
) -> None:
    ctx.log(f"$ {' '.join(command)}")
    try:
        completed = subprocess.run(
            command,
            cwd=cwd,
            env=env,
            text=True,
            capture_output=True,
        )
    except FileNotFoundError as exc:
        ctx.log(f"FAILED: {command[0]} was not found")
        raise subprocess.CalledProcessError(127, command) from exc
    if completed.stdout:
        ctx.log("stdout:\n" + completed.stdout.rstrip())
    if completed.stderr:
        ctx.log("stderr:\n" + completed.stderr.rstrip())
    if completed.returncode != 0:
        ctx.log(f"FAILED: {' '.join(command)} exited with {completed.returncode}")
        raise subprocess.CalledProcessError(completed.returncode, command)


def log_environment(ctx: Context) -> None:
    marker_value = os.environ.get(DEVCONTAINER_MARKER)
    if marker_value == "1":
        ctx.log(f"Environment: running inside expected dev container ({DEVCONTAINER_MARKER}=1)")
        return

    ctx.log(f"WARNING: expected dev container marker is missing ({DEVCONTAINER_MARKER}=1).")
    ctx.log(
        "WARNING: this runner is normally meant to run inside the dev container; "
        "host macOS is not expected to have cmake, ninja, pytest, or ruff installed."
    )
    ctx.log(
        "WARNING: continuing anyway so failures clearly show which container-provided "
        "tool is unavailable."
    )


def step_tool_versions(ctx: Context) -> None:
    commands = [
        [sys.executable, "--version"],
        ["cmake", "--version"],
        ["ninja", "--version"],
        [sys.executable, "-m", "pytest", "--version"],
        [sys.executable, "-m", "ruff", "--version"],
    ]
    for command in commands:
        if command[0] != sys.executable and shutil.which(command[0]) is None:
            ctx.log(f"{command[0]}: not found")
            continue
        run_command(ctx, command)


def step_cpp_configure(ctx: Context) -> None:
    run_command(ctx, ["cmake", "-S", "cpp", "-B", str(BUILD_DIR), "-G", "Ninja"])


def step_cpp_build(ctx: Context) -> None:
    run_command(ctx, ["cmake", "--build", str(BUILD_DIR), "--target", "hello_world"])


def step_ruff_format_check(ctx: Context) -> None:
    run_command(ctx, [sys.executable, "-m", "ruff", "format", "--check", "."])


def step_ruff_lint(ctx: Context) -> None:
    run_command(ctx, [sys.executable, "-m", "ruff", "check", "."])


def step_python_tests(ctx: Context) -> None:
    env = {
        **os.environ,
        "PYTHONPATH": str(REPO_ROOT / "python" / "sample_app"),
    }
    if CPP_EXE.exists():
        env["CPP_HELLO_EXE"] = str(CPP_EXE)
    run_command(ctx, [sys.executable, "-m", "pytest"], env=env)


def step_python_unit_tests(ctx: Context) -> None:
    env = {
        **os.environ,
        "PYTHONPATH": str(REPO_ROOT / "python" / "sample_app"),
    }
    run_command(ctx, [sys.executable, "-m", "pytest", "-m", "not integration"], env=env)


def step_clean_release_artifacts(ctx: Context) -> None:
    if RELEASE_DIR.exists():
        shutil.rmtree(RELEASE_DIR)
    RELEASE_DIR.mkdir(parents=True, exist_ok=True)
    ctx.log(f"Prepared {RELEASE_DIR}")


def step_release_smoke(ctx: Context) -> None:
    run_command(
        ctx,
        [
            sys.executable,
            "-m",
            "sample_app",
            "--cpp-exe",
            str(CPP_EXE),
        ],
        env={**os.environ, "PYTHONPATH": str(REPO_ROOT / "python" / "sample_app")},
    )


def step_collect_release_artifacts(ctx: Context) -> None:
    RELEASE_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copy2(CPP_EXE, RELEASE_DIR / "hello_world")
    manifest = RELEASE_DIR / "manifest.txt"
    manifest.write_text(
        "\n".join(
            [
                f"profile={ctx.profile}",
                f"created_at={datetime.now(UTC).isoformat(timespec='seconds')}",
                "files=hello_world",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    ctx.log(f"Wrote release artifacts to {RELEASE_DIR}")


STEP_REGISTRY: dict[str, Callable[[Context], None]] = {
    "tool_versions": step_tool_versions,
    "cpp_configure": step_cpp_configure,
    "cpp_build": step_cpp_build,
    "ruff_format_check": step_ruff_format_check,
    "ruff_lint": step_ruff_lint,
    "python_unit_tests": step_python_unit_tests,
    "python_tests": step_python_tests,
    "clean_release_artifacts": step_clean_release_artifacts,
    "release_smoke": step_release_smoke,
    "collect_release_artifacts": step_collect_release_artifacts,
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run repo-local CI profiles.")
    parser.add_argument("--profile", required=True, help="CI profile to run.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    profiles = load_profiles(CONFIG_PATH)
    if args.profile not in profiles:
        print(
            f"Unknown profile {args.profile!r}. Available: {', '.join(sorted(profiles))}",
            file=sys.stderr,
        )
        return 2

    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    log_name = f"ci-{args.profile}-{datetime.now(UTC).strftime('%Y%m%dT%H%M%SZ')}.log"
    ctx = Context(profile=args.profile, log_path=LOGS_DIR / log_name)
    ctx.log(f"Starting CI profile: {args.profile}")
    log_environment(ctx)

    try:
        for step_name in profiles[args.profile]:
            step = STEP_REGISTRY.get(step_name)
            if step is None:
                raise ValueError(f"Unknown step {step_name!r}")
            ctx.log(f"==> {step_name}")
            step(ctx)
    except Exception as exc:
        ctx.log(f"Profile failed: {exc}")
        return 1

    ctx.log(f"Profile passed: {args.profile}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
