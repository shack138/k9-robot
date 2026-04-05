cmake_minimum_required(VERSION 3.5)
project(k9_face_detection)

find_package(ament_cmake REQUIRED)
find_package(rclpy REQUIRED)

ament_python_install_package(${PROJECT_NAME})

install(
  DIRECTORY k9_face_detection
  DESTINATION lib/python3/dist-packages
)

install(
  PROGRAMS
    k9_face_detection/face_detector.py
  DESTINATION lib/${PROJECT_NAME}
)

ament_package()
