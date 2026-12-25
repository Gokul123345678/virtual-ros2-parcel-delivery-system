from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(package='p01_robot_messaging', executable='delivery_robot', output='screen',
             parameters=[{'robot_name': 'gokul_bot', 'speed_mps': 1.0}]),
        Node(package='p01_robot_messaging', executable='dispatcher', output='screen'),
    ])
