#!/usr/bin/env python3
# Copyright (c) 2026 Takumi Watanabe
# BSD 3-Clause License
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
