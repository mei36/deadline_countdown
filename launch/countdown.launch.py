# SPDX-FileCopyrightText: 2026 Meina Fukazawa
# SPDX-License-Identifier: BSD-3-Clause
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    example = get_package_share_directory('deadline_countdown') + '/config/deadlines.yaml'
    return LaunchDescription([
        DeclareLaunchArgument('deadlines_file', default_value=example),
        Node(
            package='deadline_countdown',
            executable='countdown',
            output='screen',
            parameters=[{'deadlines_file': LaunchConfiguration('deadlines_file')}],
        ),
    ])
