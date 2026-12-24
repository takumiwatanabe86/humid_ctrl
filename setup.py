#!/usr/bin/env python3
# Copyright (c) 2026 Takumi Watanabe
# SPDX-FileCopyrightText: 2026 Takumi Watanabe
# SPDX-License-Identifier: BSD-3-Clause

from setuptools import find_packages, setup

package_name = 'humid_ctrl'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Takumi Watanabe',
    maintainer_email='dottokomu228@gmail.com',
    description='湿度の将来予測に基づいて加湿を制御するROS 2パッケージ',
    license='BSD-3-Clause',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'humidity_predictor = humid_ctrl.humidity_predictor:main',
        ],
    },
)
