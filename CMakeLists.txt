cmake_minimum_required(VERSION 3.20)

project(RIPE_Rural_Infrastructure_Planning_and_Evaluation_Network VERSION 1.0.0 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

add_executable(ripe-score main.cpp)

if(MSVC)
    target_compile_options(ripe-score PRIVATE /W4 /permissive-)
else()
    target_compile_options(ripe-score PRIVATE -Wall -Wextra -Wpedantic -Wconversion)
endif()

include(CTest)
if(BUILD_TESTING)
    add_test(NAME score_help COMMAND ripe-score --help)
    add_test(NAME score_version COMMAND ripe-score --version)
    add_test(NAME score_calculates_expected_total COMMAND ripe-score --score 5 4 5 3 4 4 5)
    set_tests_properties(score_calculates_expected_total PROPERTIES PASS_REGULAR_EXPRESSION "Priority score: 88.0/100")
    add_test(NAME score_rejects_invalid_input COMMAND ripe-score --score 0 3 3 3 3 3 3)
    set_tests_properties(score_rejects_invalid_input PROPERTIES WILL_FAIL TRUE)
endif()
