from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(
            package='k9_piper_voice',
            executable='k9_tts_node',
            name='k9_tts_node',
            output='screen'
        )
    ])
