cmake_minimum_required(VERSION 3.15)
project(hybrid_video_player)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# Find required packages
find_package(PkgConfig REQUIRED)

# FFmpeg libraries
pkg_check_modules(LIBAV REQUIRED IMPORTED_TARGET
    libavformat
    libavcodec
    libavutil
    libswscale
)

# Python and pybind11
find_package(Python3 COMPONENTS Interpreter Development REQUIRED)
find_package(pybind11 CONFIG REQUIRED)

# Build the Python extension module
pybind11_add_module(video_decoder
    cpp/decoder.cpp
    cpp/bindings.cpp
)

# Link FFmpeg libraries
target_link_libraries(video_decoder PRIVATE
    PkgConfig::LIBAV
)

# Include directories
target_include_directories(video_decoder PRIVATE
    ${CMAKE_CURRENT_SOURCE_DIR}/cpp
)

# Installation
install(TARGETS video_decoder
    LIBRARY DESTINATION ${CMAKE_INSTALL_PREFIX}
)
