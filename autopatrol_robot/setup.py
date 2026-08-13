from setuptools import find_packages, setup
import os
from glob import glob
package_name = 'autopatrol_robot'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name+"/config", ['config/patrol_config.yaml']),

        # 这里的元组就相当于执行了 install：把 launch 文件夹下的文件安装到 install/.../share/... 目录
    ('share/' + package_name + '/launch', ['launch/autopatrol.launch.py']),
    ],
    
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='jiang',
    maintainer_email='2840672015@qq.com',
    description='TODO: Package description',
    license='Apache-2.0',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'patrol_node = autopatrol_robot.patrol_node:main',
            'speaker = autopatrol_robot.speaker:main',
        ],
    },
)
