#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Takumi Watanabe
# SPDX-License-Identifier: BSD-3-Clause


import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32


class HumidityPredictor(Node):
    def __init__(self):
        super().__init__('humidity_predictor')
        self.subscription = self.create_subscription(
            Float32,
            '/humidity',
            self.humidity_callback,
            10
        )


def main(args=None):
    rclpy.init(args=args)

    node = HumidityPredictor()

    rclpy.spin(node)

    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
