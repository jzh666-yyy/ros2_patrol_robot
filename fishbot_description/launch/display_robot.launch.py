import launch
import launch_ros
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    #获取默认的URDF文件路径
    urdf_file_path = get_package_share_directory('fishbot_description') 
    #default_model_path = urdf_file_path + '/urdf/first_robot.urdf'  #第一个URDF文件路径
    default_model_path = urdf_file_path + '/urdf/first_robot.urdf.xacro'    #第二个用xacro文件路径
    #还可以在终端用ros2 launch fishbot_description  display_robot.launch.py model:=/home/jiang/UAV_Project/chapt6/chapt6_ws/src/fishbot_description/urdf/first_robot.urdf.xacro
    #ros2 launch fishbot_description display_robot.launch.py model:=/home/jiang/UAV_Project/chapt6/chapt6_ws/src/fishbot_description/urdf/fishbot/fishbot.urdf.xacro
    
    default_rviz_config_path = urdf_file_path + '/config/rviz/display_model.rviz'
    #为launch声明参数
    action_declare_arg_node_path = launch.actions.DeclareLaunchArgument(
        name='model', default_value=str(default_model_path), description='URDF的绝对路径')

    #获取文件内容生成新参数

    #第一个URDF文件路径的使用方法
    #robot_description= launch_ros.parameter_descriptions.ParameterValue(
    #    launch.substitutions.Command(['cat ', launch.substitutions.LaunchConfiguration('model')]),
    #         # cat 的本质就是“把 URDF 文件文本吐出来给节点用”。


    #第二个用xacro文件路径
    robot_description= launch_ros.parameter_descriptions.ParameterValue(
            launch.substitutions.Command(['xacro ', launch.substitutions.LaunchConfiguration('model')]),
             # xacro的本质就是“把xacro转化成 URDF 文件文本吐出来给节点用”。

        value_type=str
    )

    #机器人状态发布节点
    robot_state_publisher_node = launch_ros.actions.Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'robot_description': robot_description}] 
          # 它要解析整份 URDF，
         # 才能算出各连杆的 TF，所以你必须在 
         # parameters 里显式传 robot_description
    )

    #关节状态发布节点
    joint_state_publisher_node = launch_ros.actions.Node(
        package='joint_state_publisher',
        executable='joint_state_publisher',

    )

    #Rviz2节点
    rviz_node = launch_ros.actions.Node(
        package='rviz2',
        executable='rviz2',
        arguments=['-d', default_rviz_config_path],
        # -d 这是 rviz2 的参数，
        # 意思是“加载指定的配置文件”。

        # parameters例子就是 robot_description，
        # 这种属于节点配置数据。

        # arguments launch 只是把它拼到启动命令后面，
        # 不会当成 ROS 参数解析，就是传给 rviz2 程序的启动参数

    )

    return launch.LaunchDescription([
        action_declare_arg_node_path,
        robot_state_publisher_node,
        joint_state_publisher_node,
        rviz_node
    ])
