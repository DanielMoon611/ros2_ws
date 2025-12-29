from setuptools import setup, find_packages
from glob import glob
import os

package_name = 'my_ros2_assignment'

setup(
    name=package_name,
    version='0.0.0',

    packages=find_packages(exclude=['test']),

    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),

        ('share/' + package_name, ['package.xml']),

        (os.path.join('share', package_name, 'srv'),
            glob('srv/*.srv')),
    ],

    install_requires=['setuptools'],
    zip_safe=True,

    maintainer='lxxnxdlxnx',
    maintainer_email='lxxnxdlxnx@todo.todo',
    description='ROS2 MoveIt2 GUI-based robot arm control assignment',
    license='Apache License 2.0',

    extras_require={
        'test': ['pytest'],
    },

    entry_points={
        'console_scripts': [
            'my_node = my_ros2_assignment.my_node:main',
        ],
    },
)
