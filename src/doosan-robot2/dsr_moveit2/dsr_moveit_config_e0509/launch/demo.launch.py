import os

from launch import LaunchDescription
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
from moveit_configs_utils import MoveItConfigsBuilder


def generate_launch_description():

    # ------------------------------------------------
    # MoveIt configuration (Fake Controller)
    # ------------------------------------------------
    moveit_config = (
        MoveItConfigsBuilder(
            "e0509",
            package_name="dsr_moveit_config_e0509"
        )
        .robot_description(file_path="config/e0509.urdf.xacro")
        .robot_description_semantic(file_path="config/dsr.srdf")
        .to_moveit_configs()
    )

    # ------------------------------------------------
    # Move Group (MoveIt2 core)
    # ------------------------------------------------
    move_group_node = Node(
        package="moveit_ros_move_group",
        executable="move_group",
        output="screen",
        parameters=[moveit_config.to_dict()],
    )

    # ------------------------------------------------
    # RViz
    # ------------------------------------------------
    rviz_config = os.path.join(
        get_package_share_directory("dsr_moveit_config_e0509"),
        "launch",
        "moveit.rviz",
    )

    rviz_node = Node(
        package="rviz2",
        executable="rviz2",
        name="rviz2",
        arguments=["-d", rviz_config],
        parameters=[
            moveit_config.robot_description,
            moveit_config.robot_description_semantic,
            moveit_config.planning_pipelines,
            moveit_config.robot_description_kinematics,
        ],
        output="log",
    )

    # ------------------------------------------------
    # Static TF (world -> base_link)
    # ------------------------------------------------
    static_tf_node = Node(
        package="tf2_ros",
        executable="static_transform_publisher",
        arguments=["0", "0", "0", "0", "0", "0", "world", "base_link"],
    )

    # ------------------------------------------------
    # Robot State Publisher
    # ------------------------------------------------
    robot_state_publisher_node = Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        parameters=[moveit_config.robot_description],
        output="both",
    )

    # ------------------------------------------------
    # Launch
    # ------------------------------------------------
    return LaunchDescription(
        [
            rviz_node,
            static_tf_node,
            robot_state_publisher_node,
            move_group_node,
        ]
    )

