#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Takumi Watanabe
# SPDX-License-Identifier: BSD-3-Clause


import rclpy
import time
from rclpy.node import Node
from std_msgs.msg import Float32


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

    def humidity_callback(self, msg):
        humidity = msg.data
        current_time = time.time()

        self.humidity_history.append(humidity)
        self.time_history.append(current_time)

        self.get_logger().info(f'現在の湿度: {humidity:.1f}%')


def main(args=None):
    rclpy.init(args=args)

    node = HumidityPredictor()

    rclpy.spin(node)

    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
