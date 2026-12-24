# SPDX-FileCopyrightText: 2026 Meina Fukazawa
# SPDX-License-Identifier: BSD-3-Clause
import time

from deadline_countdown.node import CountdownNode
import pytest
import rclpy
from rclpy.executors import SingleThreadedExecutor
from rclpy.parameter import Parameter
from std_msgs.msg import Int32, String


@pytest.fixture
def ros():
    rclpy.init()
    yield
    rclpy.shutdown()


def test_publishes_countdown_and_reloads_file(ros, tmp_path):
    path = tmp_path / 'deadlines.yaml'
    path.write_text('deadlines:\n- {name: report, date: 2027-01-15}\n', encoding='utf-8')
    node = CountdownNode(parameter_overrides=[
        Parameter('deadlines_file', value=str(path)),
        Parameter('period', value=0.1),
        Parameter('today', value='2027-01-10'),
    ])
    listener = rclpy.create_node('listener')
    texts, days = [], []
    listener.create_subscription(String, 'deadline/next', lambda m: texts.append(m.data), 10)
    listener.create_subscription(Int32, 'deadline/days_left', lambda m: days.append(m.data), 10)
    executor = SingleThreadedExecutor()
    executor.add_node(node)
    executor.add_node(listener)

    def wait_for(condition):
        end = time.time() + 10
        while time.time() < end and not condition():
            executor.spin_once(timeout_sec=0.1)
        assert condition()

    wait_for(lambda: '[注意] report: あと5日' in texts and 5 in days)
    path.write_text('deadlines:\n- {name: exam, date: 2027-01-30}\n', encoding='utf-8')
    wait_for(lambda: 'exam: あと20日' in texts and 20 in days)

    executor.shutdown()
    node.destroy_node()
    listener.destroy_node()


def test_period_accepts_integer(ros, tmp_path):
    node = CountdownNode(parameter_overrides=[
        Parameter('deadlines_file', value=str(tmp_path / 'deadlines.yaml')),
        Parameter('period', value=1),
    ])
    node.destroy_node()
