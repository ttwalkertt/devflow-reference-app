# Codex Workflow

Codex should treat this repository as the reference implementation for a
repo-declared, container-executed, GitHub-enforced workflow.

## Current Scope

- Source changes should be validated through `ci/run_ci.py`.
- CI behavior should be changed in repo-local files first.
- GitHub Actions should stay thin and mostly invoke repo-local scripts.
- Generated logs belong in `artifacts/logs/`.
- Release-candidate outputs belong in `artifacts/release/`.

## Future AI Review

AI review is intentionally not functional yet. A later iteration will add an
explicit review step once the baseline development workflow is stable.
