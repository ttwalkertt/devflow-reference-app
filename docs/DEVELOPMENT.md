# Development

This repository is a reference implementation, not a generic bootstrapper.
Keep changes small, explicit, and easy to inspect.

## Environment

Use the dev container for normal development and CI validation. It defines the
expected Python and C++ toolchain:

- Python 3.12 or later
- pytest
- ruff
- CMake
- Ninja
- a C++20-capable compiler

The devcontainer image installs the Python and C++ development requirements at
build time. Local host installs are not required for repository development
beyond having a container runtime capable of building and running the
devcontainer.

`./ci/run_ci.py` should normally be run inside the dev container. Running it
from a macOS host shell is allowed, but it will warn that the expected
`DEVFLOW_IN_DEVCONTAINER=1` marker is missing and may fail when it reaches
container-provided tools such as CMake, Ninja, pytest, or ruff.

## How To Enter The Dev Container

From an editor with Dev Containers support, open this repository and choose
**Reopen in Container**. The container sets `DEVFLOW_IN_DEVCONTAINER=1`, which
`ci/run_ci.py` uses to confirm it is running in the expected environment.

From a shell with Docker or Colima available, you can build and run the same
container image directly:

```sh
docker build -f .devcontainer/Dockerfile -t devflow-reference-app-devcontainer .
docker run --rm \
  -e DEVFLOW_IN_DEVCONTAINER=1 \
  -v "$PWD:/workspaces/devflow-reference-app" \
  -w /workspaces/devflow-reference-app \
  devflow-reference-app-devcontainer \
  ./ci/run_ci.py --profile pr
```

GitHub Actions also runs the repo-local CI command through the dev container.

## Common Commands

Inside the dev container, run quick checks:

```sh
./ci/run_ci.py --profile quick
```

The quick profile is Python-only, but it still expects the container-provided
Python dependencies.

Check the active development environment:

```sh
./scripts/check-env.sh
```

Inside the dev container, run the pull-request profile:

```sh
./ci/run_ci.py --profile pr
```

Inside the dev container, run the release-candidate profile:

```sh
./ci/run_ci.py --profile release-candidate
```

CI logs are written to `artifacts/logs/`.

## Design Rules

- Put build/test/lint orchestration in `ci/run_ci.py`.
- Keep GitHub Actions thin.
- Keep dependencies minimal.
- Prefer boring, inspectable steps over clever abstractions.
