# SPDX-FileCopyrightText: 2026 Meina Fukazawa
# SPDX-License-Identifier: BSD-3-Clause
"""ROS 2 node that publishes the countdown to the next deadline."""

import datetime

from rcl_interfaces.msg import ParameterDescriptor
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from std_msgs.msg import Int32, String
import yaml

from deadline_countdown.core import (
    make_message, next_deadline, parse_date, parse_deadlines)


class CountdownNode(Node):

    def __init__(self, **kwargs):
        super().__init__('deadline_countdown', **kwargs)
        self.path = self.declare_parameter('deadlines_file', '').value
        any_type = ParameterDescriptor(dynamic_typing=True)
        period = float(self.declare_parameter('period', 5.0, any_type).value)
        self.warn_days = self.declare_parameter('warn_days', 7).value
        today = self.declare_parameter('today', '').value

        if not self.path:
            raise ValueError('parameter "deadlines_file" is required')
        if period <= 0:
            raise ValueError('parameter "period" must be positive')
        self.fixed_today = parse_date(today) if today else None

        self.text_pub = self.create_publisher(String, 'deadline/next', 10)
        self.days_pub = self.create_publisher(Int32, 'deadline/days_left', 10)
        self.last_log = None
        self.create_timer(period, self.publish)

    def publish(self):
        # The file is read every time so that edits apply without a restart.
        try:
            with open(self.path, encoding='utf-8') as f:
                deadlines = parse_deadlines(f.read())
        except (OSError, ValueError, yaml.YAMLError) as e:
            self.log_on_change(f'cannot read {self.path}: {e}', error=True)
            return

        today = self.fixed_today or datetime.date.today()
        result = next_deadline(deadlines, today)
        text = make_message(result, self.warn_days)
        self.text_pub.publish(String(data=text))
        if result is not None:
            self.days_pub.publish(Int32(data=result[1]))
        self.log_on_change(text)

    def log_on_change(self, message, error=False):
        if message == self.last_log:
            return
        self.last_log = message
        if error:
            self.get_logger().error(message)
        else:
            self.get_logger().info(message)


def main():
    try:
        rclpy.init()
        rclpy.spin(CountdownNode())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        rclpy.try_shutdown()
