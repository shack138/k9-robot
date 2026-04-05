from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='roboclaw_control',
            executable='roboclaw_node',
            name='roboclaw',
            output='screen',
            parameters=['/home/k9/ros2_jazzy/src/roboclaw_control/config/roboclaw.yaml']
        )
    ])
