# Copyright 2026 Takumi Watanabe
#
# Redistribution and use in source and binary forms, with or without
# modification, are permitted provided that the following conditions are met:
#
#    * Redistributions of source code must retain the above copyright
#      notice, this list of conditions and the following disclaimer.
#
#    * Redistributions in binary form must reproduce the above copyright
#      notice, this list of conditions and the following disclaimer in the
#      documentation and/or other materials provided with the distribution.
#
#    * Neither the name of the copyright holder nor the names of its
#      contributors may be used to endorse or promote products derived from
#      this software without specific prior written permission.
#
# THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
# AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
# IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE
# ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE
# LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR
# CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF
# SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS
# INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN
# CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE)
# ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE
# POSSIBILITY OF SUCH DAMAGE.
# SPDX-FileCopyrightText: 2026 Takumi Watanabe
# SPDX-License-Identifier: BSD-3-Clause

import time

from humid_ctrl.humidity_predictor import HumidityPredictor
import rclpy
from rclpy.executors import SingleThreadedExecutor
from rclpy.node import Node
from std_msgs.msg import Bool, Float32


def test_humidity_predictor_publishes_on_and_off():
    rclpy.init()

    predictor = HumidityPredictor()
    test_node = Node('humidity_predictor_test')

    humidity_publisher = test_node.create_publisher(
        Float32, '/humidity', 10
    )

    received_commands = []
    test_node.create_subscription(
        Bool,
        '/humidifier_command',
        lambda msg: received_commands.append(msg.data),
        10
    )

    executor = SingleThreadedExecutor()
    executor.add_node(predictor)
    executor.add_node(test_node)

    try:
        timeout = time.monotonic() + 5.0
        while (
            humidity_publisher.get_subscription_count() == 0
            or predictor.publisher.get_subscription_count() == 0
        ):
            executor.spin_once(timeout_sec=0.1)
            assert time.monotonic() < timeout

        first = Float32()
        first.data = 40.5
        humidity_publisher.publish(first)

        timeout = time.monotonic() + 2.0
        while len(predictor.humidity_history) < 1:
            executor.spin_once(timeout_sec=0.1)
            assert time.monotonic() < timeout

        time.sleep(1.0)

        second = Float32()
        second.data = 40.4
        humidity_publisher.publish(second)

        timeout = time.monotonic() + 3.0
        while not received_commands:
            executor.spin_once(timeout_sec=0.1)
            assert time.monotonic() < timeout

        assert received_commands[-1] is True

        third = Float32()
        third.data = 50.0
        humidity_publisher.publish(third)

        timeout = time.monotonic() + 3.0
        while len(received_commands) < 2:
            executor.spin_once(timeout_sec=0.1)
            assert time.monotonic() < timeout

        assert received_commands[-1] is False

    finally:
        executor.remove_node(predictor)
        executor.remove_node(test_node)
        predictor.destroy_node()
        test_node.destroy_node()
        executor.shutdown()
        rclpy.shutdown()
