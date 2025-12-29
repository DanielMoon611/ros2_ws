cmake_minimum_required(VERSION 3.8)
project(my_ros2_assignment)

find_package(ament_cmake REQUIRED)
find_package(rosidl_default_generators REQUIRED)

# Service
rosidl_generate_interfaces(${PROJECT_NAME}
  "srv/MoveArm.srv"
)

ament_export_dependencies(rosidl_default_runtime)

# Python nodes install
install(
  PROGRAMS
    my_ros2_assignment/my_node.py
    my_ros2_assignment/gui.py
  DESTINATION lib/${PROJECT_NAME}
)

ament_package()

