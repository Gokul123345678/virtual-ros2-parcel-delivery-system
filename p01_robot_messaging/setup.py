from glob import glob

from setuptools import setup

package_name = 'p01_robot_messaging'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', glob('launch/*')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Gokul Parthasarathy',
    maintainer_email='your.email@example.com',
    description='Parcel Delivery Messaging System',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'delivery_robot = p01_robot_messaging.delivery_robot:main',
            'dispatcher = p01_robot_messaging.dispatcher:main',
        ],
    },
)
