cmake_minimum_required(VERSION 3.8)
project(fishbot_description)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# find dependencies
find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(geometry_msgs REQUIRED)

if(BUILD_TESTING)
  find_package(ament_lint_auto REQUIRED)
  # the following line skips the linter which checks for copyrights
  # comment the line when a copyright and license is added to all source files
  set(ament_cmake_copyright_FOUND TRUE)
  # the following line skips cpplint (only works in a git repo)
  # comment the line when this package is in a git repo and when
  # a copyright and license is added to all source files
  set(ament_cmake_cpplint_FOUND TRUE)
  ament_lint_auto_find_test_dependencies()
endif()

# ==================== 添加 C++ 节点编译 ====================
# 1. 编译节点 (假设你的 C++ 源码文件保存在 src/fishbot_circle.cpp)
add_executable(fishbot_circle src/fishbot_circle.cpp)

# 2. 关联 ROS 2 依赖库
ament_target_dependencies(fishbot_circle
  rclcpp
  geometry_msgs
)

# 3. 安装可执行文件到 lib 目录 (供 ros2 run 找到)
install(TARGETS
  fishbot_circle
  DESTINATION lib/${PROJECT_NAME}
)
# ==========================================================

# 安装资源目录 (launch, urdf, config, world)
install(DIRECTORY launch urdf config world
  DESTINATION share/${PROJECT_NAME}
)

ament_package()