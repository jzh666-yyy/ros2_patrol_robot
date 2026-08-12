import launch
import launch_ros
from ament_index_python.packages import get_package_share_directory
from launch.launch_description_sources import PythonLaunchDescriptionSource

def generate_launch_description():
    #获取默认文件路径
    robot_name_in_model = 'fishbot'
    urdf_tutorial_path = get_package_share_directory('fishbot_description') 
    default_model_path = urdf_tutorial_path + '/urdf/fishbot/fishbot.urdf.xacro'    #第二个用xacro文件路径
    default_world_path = urdf_tutorial_path + '/world/custom_room.world'

    #为launch声明参数
    action_declare_arg_node_path = launch.actions.DeclareLaunchArgument(
        name='model', default_value=str(default_model_path), description='URDF的绝对路径')
    #获取文件内容生成新参数
    robot_description= launch_ros.parameter_descriptions.ParameterValue(
                launch.substitutions.Command(['xacro ', launch.substitutions.LaunchConfiguration('model')]),
                value_type=str)

    #机器人状态发布节点
    robot_state_publisher_node = launch_ros.actions.Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'robot_description': robot_description}] 
              # 它要解析整份 URDF，
             # 才能算出各连杆的 TF，所以你必须在 
             # parameters 里显式传 robot_description
    )

    #通过include_launch_description来包含gazebo.launch.py
    launch_gazebo = launch.actions.IncludeLaunchDescription(
        PythonLaunchDescriptionSource([get_package_share_directory('gazebo_ros'), '/launch/gazebo.launch.py']),
        #用了包含（Include）：你只需要写一行 IncludeLaunchDescription，把官方现成的 gazebo.launch.py 拿过来，
        # 顺便把你的地图文件 default_world_path 作为参数传进去就行了。这相当于在你的代码里“调用了一个别人写好的强大函数”。

        launch_arguments={('world', default_world_path), ('verbose', 'true')}
        #世界模型，以及verbose是否显示详细日志
    )

    #请求Gazebp加载机器人
    spawn_entity_node = launch_ros.actions.Node(
        package='gazebo_ros', executable='spawn_entity.py',
        # 去监听 '/robot_description' 话题
        arguments=['-topic', 'robot_description', '-entity', robot_name_in_model]
        
    )

    # 4. 新增：启动你写的控制小车画圆的 C++ 节点
    fishbot_circle_node = launch_ros.actions.Node(
        package='fishbot_description',  # 你的包名
        executable='fishbot_circle',     # CMakeLists.txt 里 add_executable 的名字
        name='fishbot_circle'            # 节点名（可选）
    )

    #加载并激活fishbot_joint_state_broadcaster,打开这个控制器才能与gazebo仿真环境进行交互，从而发布轮子的tf
    load_joint_state_controller = launch.actions.ExecuteProcess(
            cmd=['ros2', 'control', 'load_controller', '--set-state', 'active', 'fishbot_joint_state_broadcaster'],
            output='screen'
        )

    #加载并激活fishbot_effort_controller,打开这个控制器才能与gazebo仿真环境进行交互，从而发布可以控制关节
    load_fishbot_effort_controller = launch.actions.ExecuteProcess(
                cmd=['ros2', 'control', 'load_controller', '--set-state', 'active', 'fishbot_effort_controller'],
                output='screen'
            )

    #加载并激活fishbot_diff_drive_controller,打开这个控制器才能与gazebo仿真环境进行交互，从而发布可以控制关节
    load_fishbot_diff_drive_controller = launch.actions.ExecuteProcess(
                    cmd=['ros2', 'control', 'load_controller', '--set-state', 'active', 'fishbot_diff_drive_controller'],
                    output='screen'
                )
    


    return launch.LaunchDescription([
        action_declare_arg_node_path,  #声明模型路径，方便后续修改
        robot_state_publisher_node,     #接收paras转化后的urdf字符串信息机器人状态发布节点，话题'robot_description'接收到
        launch_gazebo,                  #打开此launch打开gazebo仿真环境
        spawn_entity_node,              #请求Gazebo加载机器人，加载话题'robot_description'接收到
        #fishbot_circle_node,            #启动控制小车画圆的 C++ 节点
        #当机器人spawn_entity_node启动后，加载除了模型，才能加载并激活fishbot_joint_state_broadcaster
        launch.actions.RegisterEventHandler(
            event_handler=launch.event_handlers.OnProcessExit(
                target_action=spawn_entity_node,
                on_exit=[load_joint_state_controller],
            )
        ),
        # #当joint_state_broadcaster激活后，再加载effort控制器
        #         launch.actions.RegisterEventHandler(
        #             event_handler=launch.event_handlers.OnProcessExit(
        #                 target_action=load_joint_state_controller,
        #                 on_exit=[load_fishbot_effort_controller],
        #             )
        # ),

        #当joint_state_broadcaster激活后，再加载effort控制器
                        launch.actions.RegisterEventHandler(
                            event_handler=launch.event_handlers.OnProcessExit(
                                target_action=load_joint_state_controller,
                                on_exit=[load_fishbot_diff_drive_controller],
                            )
                ),

        ])