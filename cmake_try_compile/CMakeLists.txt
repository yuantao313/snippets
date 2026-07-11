cmake_minimum_required(VERSION 3.18)
project(cmake_try_compile LANGUAGES CXX)

try_compile(TRY_OK
    "${CMAKE_BINARY_DIR}/try_build"
    "${CMAKE_CURRENT_SOURCE_DIR}/add_impl.cpp"
    COMPILE_DEFINITIONS "-DTRY_COMPILE"
    OUTPUT_VARIABLE TRY_LOG)
if(TRY_OK)
    message(STATUS "try_compile OK")
else()
    message(FATAL_ERROR "try_compile FAILED:\n${TRY_LOG}")
endif()

add_executable(test_jit test.cpp add_jit.cpp)
target_compile_definitions(test_jit PRIVATE
    -DADD_IMPL_SRC="${CMAKE_CURRENT_SOURCE_DIR}/add_impl.cpp")
if(APPLE)
    target_link_libraries(test_jit PRIVATE ${CMAKE_DL_LIBS})
endif()