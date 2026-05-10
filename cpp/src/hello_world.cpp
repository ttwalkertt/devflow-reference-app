#include <iostream>

int main() {
    // This executable is intentionally tiny. The repository is demonstrating how
    // Python can control and test a C++ program in a shared workflow, not trying
    // to build a feature-rich C++ application yet.

    // Keep stdout as the program's contract with the Python controller. The
    // Python side captures this line, combines it with its own message, and then
    // decides what to print or log.
    std::cout << "hello from C++" << '\n';

    // Returning zero tells CMake, pytest, and the Python subprocess wrapper that
    // the native executable completed successfully.
    return 0;
}
