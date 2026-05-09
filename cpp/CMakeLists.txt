cmake_minimum_required(VERSION 3.22)

project(devflow_hello_world LANGUAGES CXX)

add_executable(hello_world src/hello_world.cpp)
target_compile_features(hello_world PRIVATE cxx_std_20)
