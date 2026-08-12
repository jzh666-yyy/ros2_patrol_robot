from setuptools import find_packages, setup

package_name = 'fishbot_application'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools',
        'rclpy',
        'geometry_msgs',
        'nav2_simple_commander',
        ],
    zip_safe=True,
    maintainer='jiang',
    maintainer_email='2840672015@qq.com',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'init_robot_pose = fishbot_application.init_robot_pose:main',
            'tf_listener = fishbot_application.tf_listener:main',
            'nav_to_pose = fishbot_application.nav_to_pose:main',

            'waypoint_follower = fishbot_application.waypoint_follower:main'
        ],
    },
)
