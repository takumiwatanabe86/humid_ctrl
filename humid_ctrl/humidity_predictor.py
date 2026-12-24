#!/usr/bin/env python3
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

import rclpy
from rclpy.node import Node
from std_msgs.msg import Bool, Float32


class HumidityPredictor(Node):

    def __init__(self):
        super().__init__('humidity_predictor')
        self.humidity_history = []
        self.time_history = []
        self.subscription = self.create_subscription(
            Float32,
            '/humidity',
            self.humidity_callback,
            10
        )
        self.publisher = self.create_publisher(
            Bool,
            '/humidifier_command',
            10
        )

    def humidity_callback(self, msg):
        humidity = msg.data
        current_time = time.time()

        self.humidity_history.append(humidity)
        self.time_history.append(current_time)

        if len(self.humidity_history) >= 2:
            humidity_change = self.humidity_history[-1] - self.humidity_history[-2]
            time_change = self.time_history[-1] - self.time_history[-2]

            rate = humidity_change / time_change * 60
            self.get_logger().info(f'湿度の変化速度: {rate:.2f}%/分')

            predicted_humidity = humidity + rate * 5
            self.get_logger().info(f'5分後の予測湿度: {predicted_humidity:.1f}%')

            if predicted_humidity < 40.0:
                self.get_logger().info('判定: 乾燥する可能性あり')
                command = True
                self.get_logger().info('加湿指令: ON')
            else:
                self.get_logger().info('判定: 湿度は十分')
                command = False
                self.get_logger().info('加湿指令: OFF')

            msg = Bool()
            msg.data = command
            self.publisher.publish(msg)

        self.get_logger().info(f'現在の湿度: {humidity:.1f}%')


def main(args=None):
    rclpy.init(args=args)

    node = HumidityPredictor()

    rclpy.spin(node)

    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
