# Native build on the board:  cd ~/claude-lab/app && cmake -S cpp -B build/cpp && cmake --build build/cpp -j4
# Uses the board's own OpenCV 4.2 (libopencv-dev), Qt 5.12 (qtbase5-dev) and librknnrt 1.5.0.
cmake_minimum_required(VERSION 3.10)
project(claude_lab_cpp CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
if(NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE Release)
endif()
# Put the programs next to the Python tools: app/build/yolo_cpp, app/build/qt_yolo_cpp
set(CMAKE_RUNTIME_OUTPUT_DIRECTORY ${CMAKE_SOURCE_DIR}/../build)

find_package(OpenCV 4 REQUIRED COMPONENTS core imgproc imgcodecs videoio highgui)
find_package(Threads REQUIRED)
find_library(RKNNRT rknnrt REQUIRED)
include_directories(${CMAKE_SOURCE_DIR}/../include ${CMAKE_SOURCE_DIR}/src ${OpenCV_INCLUDE_DIRS})

add_executable(yolo_cpp src/yolo_cpp.cpp)
target_link_libraries(yolo_cpp ${OpenCV_LIBS} ${RKNNRT} Threads::Threads)

find_package(Qt5 COMPONENTS Widgets)
if(Qt5_FOUND)
  set(CMAKE_AUTOMOC ON)
  add_executable(qt_yolo_cpp src/qt_yolo_cpp.cpp)
  target_link_libraries(qt_yolo_cpp Qt5::Widgets ${OpenCV_LIBS} ${RKNNRT} Threads::Threads)
else()
  message(WARNING "Qt5 Widgets not found (sudo apt install qtbase5-dev): skipping qt_yolo_cpp")
endif()
