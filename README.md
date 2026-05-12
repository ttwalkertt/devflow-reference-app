# devflow-reference-app

A minimal mixed Python/C++ reference app for proving a repo-declared,
container-executed, GitHub-enforced development workflow.

The reference app keeps the workflow intentionally small:

- The development environment is declared in `.devcontainer/`.
- GitHub Actions install the same basic toolchain and call repo-local scripts.
- `ci/run_ci.py` owns build, lint, test, and release-candidate orchestration.
- Logs are written to `artifacts/logs/`.
- Release-candidate outputs, including the runtime container image archive, are
  written to `artifacts/release/`.

## Repository Layout

```text
cpp/                         C++ hello_world executable
python/sample_app/           Python sample app and tests
ci/project-ci.yaml           Machine-readable CI profile config
ci/run_ci.py                 Repo-local CI runner
.devcontainer/               Python + C++ development container
.github/workflows/           Thin GitHub Actions wrappers
docs/                        Workflow docs
container/Dockerfile.runtime  Minimal runtime image for release candidates
```

## Run Locally

Open the repository in the dev container to use the declared build and test
environment. The container image installs Python, pytest, ruff, CMake, Ninja,
and the C++ compiler toolchain.

If you are already inside the dev container, run:

```sh
./ci/run_ci.py --profile quick
```

Run a CI profile:

```sh
./ci/run_ci.py --profile quick
./ci/run_ci.py --profile pr
./ci/run_ci.py --profile release-candidate
```

The `quick` profile runs Python lint, format, and unit checks. The `pr` and
`release-candidate` profiles require the C++ toolchain and run the mixed
Python/C++ integration path.

The `release-candidate` profile also builds the runtime container image tagged
`devflow-reference-app:release-candidate`, runs a smoke test, and writes the
image archive plus smoke logs and metadata under `artifacts/release/`.
The dev container uses the Docker-outside-of-Docker feature so this profile can
use the GitHub Actions runner Docker daemon without starting a daemon inside the
dev container.

Build and run the C++ executable directly:

```sh
cmake -S cpp -B build/cpp -G Ninja
cmake --build build/cpp --target hello_world
./build/cpp/hello_world
```

Run the Python app against the built C++ executable:

```sh
PYTHONPATH=python/sample_app python -m sample_app --run build/cpp/hello_world
```
