#!/usr/bin/env sh
set -u

status=0

mark_issue() {
    status=1
}

print_value() {
    label="$1"
    value="$2"
    printf "%-24s %s\n" "$label:" "$value"
}

find_python() {
    if command -v python3 >/dev/null 2>&1; then
        command -v python3
        return 0
    fi
    if command -v python >/dev/null 2>&1; then
        command -v python
        return 0
    fi
    return 1
}

first_line() {
    printf "%s\n" "$1" | sed -n "1p"
}

tool_version() {
    label="$1"
    tool="$2"
    command="$3"

    if ! command -v "$tool" >/dev/null 2>&1; then
        print_value "$label version" "missing"
        mark_issue
        return
    fi

    output=$($command 2>&1)
    rc=$?
    if [ "$rc" -ne 0 ]; then
        print_value "$label version" "error: $(first_line "$output")"
        mark_issue
        return
    fi

    print_value "$label version" "$(first_line "$output")"
}

python_module_version() {
    module="$1"

    if [ -z "${python_path:-}" ]; then
        print_value "$module version" "missing Python"
        mark_issue
        return
    fi

    output=$("$python_path" -m "$module" --version 2>&1)
    rc=$?
    if [ "$rc" -ne 0 ]; then
        print_value "$module version" "missing"
        mark_issue
        return
    fi

    print_value "$module version" "$(first_line "$output")"
}

if [ "${DEVFLOW_IN_DEVCONTAINER:-}" = "1" ]; then
    print_value "Inside dev container" "yes"
else
    print_value "Inside dev container" "no"
    mark_issue
fi

if python_path=$(find_python); then
    print_value "Python path" "$python_path"
    python_version=$("$python_path" --version 2>&1)
    print_value "Python version" "$python_version"
else
    python_path=""
    print_value "Python path" "missing"
    print_value "Python version" "missing"
    mark_issue
fi

tool_version "CMake" "cmake" "cmake --version"
tool_version "Ninja" "ninja" "ninja --version"
python_module_version "pytest"
python_module_version "ruff"

if [ "$status" -ne 0 ]; then
    printf "\nEnvironment check failed. Run this inside the dev container for the expected toolchain.\n" >&2
fi

exit "$status"
