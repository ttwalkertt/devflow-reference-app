# Development

This repository is a reference implementation, not a generic bootstrapper.
Keep changes small, explicit, and easy to inspect.

## Environment

Use the dev container when possible. It defines the expected Python and C++
toolchain:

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

## Common Commands

Run quick local checks:

```sh
./ci/run_ci.py --profile quick
```

The quick profile is Python-only so it can run before the C++ build toolchain
is available.

Run the pull-request profile:

```sh
./ci/run_ci.py --profile pr
```

Run the release-candidate profile:

```sh
./ci/run_ci.py --profile release-candidate
```

CI logs are written to `artifacts/logs/`.

## Design Rules

- Put build/test/lint orchestration in `ci/run_ci.py`.
- Keep GitHub Actions thin.
- Keep dependencies minimal.
- Prefer boring, inspectable steps over clever abstractions.
