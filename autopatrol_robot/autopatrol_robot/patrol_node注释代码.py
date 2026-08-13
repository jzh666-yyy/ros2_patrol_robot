# 1. ROS 2 的 Python 基础客户端库（用于节点的初始化、销毁和循环处理）
import rclpy 
# 2. 空间位姿数据类型：
#    - Pose: 包含位置 (x, y, z) 和姿态方向 (x, y, z, w)
#    - PoseStamped: 在 Pose 基础上增加了坐标系名称 (frame_id) 和时间戳 (stamp)
from geometry_msgs.msg import PoseStamped, Pose
# 3. Nav2 导航控制工具：
#    - BasicNavigator: 导航核心控制器（提供 goToPose、followWaypoints 等简单 API）
#    - TaskResult: 任务结果枚举（判断任务是成功 SUCCEEDED、取消 CANCELED 还是失败 FAILED）
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult
# 4. TF2 坐标变换监听工具：
#    - Buffer: 用于在内存中缓存和检索各个坐标系（如 map -> base_link）的相对位置关系
#    - TransformListener: 在后台实时监听并更新坐标系变换数据
from tf2_ros import TransformListener, Buffer
# 5. 角度与四元数转换工具：
#    - euler_from_quaternion: 将四元数 (x,y,z,w) 转为直观的欧拉角（俯仰 Roll/Pitch/Yaw）
#    - quaternion_from_euler: 将欧拉角（如转角 yaw）转为 ROS 2 使用的四元数 (x,y,z,w)
from tf_transformations import euler_from_quaternion, quaternion_from_euler
# 6. ROS 2 时间间隔类：用于表示一段具体的时长（如 5 秒），常用于超时判断与时间差计算
from rclpy.duration import Duration

#添加语音服务接口
from autopatrol_interfaces.srv import SpeakText

import cv2
from sensor_msgs.msg import Image
from cv_bridge import CvBridge


class PatrolNode(BasicNavigator):
    def __init__(self,node_name='patrol_node'):
        super().__init__(node_name)
        #导航相关定义
        self.declare_parameter('initial_point', [0.0, 0.0, 0.0])  # 初始点参数，默认值为 [x, y, yaw]
        # 目标点参数，默认值为 [[x, y, yaw]]，三位数字表示一个目标点的坐标和朝向，多个目标点可以用列表表示
        self.declare_parameter('target_points', [0.0, 0.0, 0.0,1.0,-3.0,1.57])  
        self.initial_point_ = self.get_parameter('initial_point').value
        self.target_points_ = self.get_parameter('target_points').value

        #实时获取机器人的位姿信息，这是监听TF坐标变换的关键步骤
        self.buffer_= Buffer() 
        self.listener = TransformListener(self.buffer_,self) 

        #添加语音合成客户端
        self.speak_client_ = self.create_client(SpeakText, 'speak_text')

        #订阅图像相关定义
        self.declare_parameter('image_save_path','')
        self.image_save_path_ = self.get_parameter('image_save_path').value
        self.bridge_ = CvBridge()
        self.laster_image = None
        self.image_subscriber_ = self.create_subscription(
            Image,
            '/camera/image_raw',
            self.image_callback,
            10
        )

    def get_pose_by_xyyaw(self,x,y,yaw):
        """
        通过 x, y, yaw 生成 PoseStamped 对象
        """
        pose = PoseStamped()
        pose.header.frame_id = "map"
        pose.pose.position.x = x
        pose.pose.position.y = y
        rotation = quaternion_from_euler(0, 0, yaw)  # 将欧拉角转换为四元数
        pose.pose.orientation.x = rotation[0]
        pose.pose.orientation.y = rotation[1]
        pose.pose.orientation.z = rotation[2]
        pose.pose.orientation.w = rotation[3]
        return pose

    def init_robot_pose(self):
        """
        初始化机器人位姿
        """
        #从参数中获取初始点，并设置机器人初始位姿
        self.initial_point_ = self.get_parameter('initial_point').value
        self.setInitialPose(self.get_pose_by_xyyaw(
                        self.initial_point_[0], self.initial_point_[1], self.initial_point_[2]))
        # 等待导航器完全就绪后，才继续执行后续操作
        self.waitUntilNav2Active()

    def get_target_points(self):
        """
        通过参数值获取目标点集合
        """
        points = []
        self.target_points_ = self.get_parameter('target_points').value
        if len(self.target_points_) % 3 != 0:
            self.get_logger().warn('target_points 参数长度不是 3 的倍数，末尾无效数据将被忽略')
        # 每 3 个数字构成一个目标点 (x, y, yaw)
        for index in range(0, len(self.target_points_) // 3):
            x = self.target_points_[index * 3]
            y = self.target_points_[index * 3 + 1]
            yaw = self.target_points_[index * 3 + 2]
            points.append(self.get_pose_by_xyyaw(x, y, yaw))
            self.get_logger().info(f'获取目标点 {index}->({x},{y},{yaw})')
        return points
      

    def nav_to_pose(self,target_pose):
        """
        导航到指定的 PoseStamped 位置
        """
        self.waitUntilNav2Active()  # 等待导航器完全就绪
        result= self.goToPose(target_pose)  # 发送导航目标点
        while not self.isTaskComplete():  # 循环等待导航任务完成
            feedback = self.getFeedback()  # 获取导航反馈信息
            if feedback:
                self.get_logger().info(
                    f'预计: {Duration.from_msg(feedback.estimated_time_remaining).nanoseconds / 1e9} 秒后到达目标点'
                )
        #最终结果判断
        result = self.getResult()
        if result == TaskResult.SUCCEEDED:
            self.get_logger().info('导航成功，已到达目标点')
        elif result == TaskResult.CANCELED:
            self.get_logger().warn('导航已取消')
        elif result == TaskResult.FAILED:
            self.get_logger().error('导航失败，未能到达目标点')
        else:
            self.get_logger().error('导航结果：返回状态无效')



    def get_current_pose(self):
        """
        通过TF获取当前机器人位姿
        """
        while rclpy.ok():
            try:
                # 获取从 map 坐标系到 base_footprint 坐标系的变换
                tf = self.buffer_.lookup_transform(
                    'map', 'base_footprint',rclpy.time.Time(seconds=0),
                            rclpy.time.Duration(seconds=1))
                transform = tf.transform
                rotation_euler = euler_from_quaternion([
                    transform.rotation.x,
                    transform.rotation.y,
                    transform.rotation.z,
                    transform.rotation.w
                ])
                self.get_logger().info(f'当前机器人位姿：平移：{transform.translation},旋转四元数：{transform.rotation},旋转欧拉角：{rotation_euler}')
                return transform
            except Exception as e:
                self.get_logger().warn(f'不能够获取坐标变换，原因：{str(e)}')


        #写到此时发现get_target_points目标点只是转化为，了三维参数的还没有传入nav_to_pose，所以肯定是要在主函数做文章


    def speech_text(self,text):
        """
        调用语音服务接口，将文本转换为语音并播放
        """
        while not self.speak_client_.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('等待语音服务接口上线...')

        request = SpeakText.Request()
        request.text = text
        future = self.speak_client_.call_async(request)
        rclpy.spin_until_future_complete(self, future)
        if future.result() is not None:
            if future.result().success:
                self.get_logger().info(f'语音播放成功: {text}')
            else:
                self.get_logger().warn(f'语音播放失败: {text}')

        else:
            self.get_logger().warn('语音服务调用失败')

    def image_callback(self, msg):
        """
        将最新的消息放到laster_image中
        """
        self.laster_image = msg

    def record_image(self):
        """
        记录图像
        """
        if self.laster_image is not None:
            pose = self.get_current_pose()
            cv_image = self.bridge_.imgmsg_to_cv2(self.laster_image)
            cv2.imwrite(f"{self.image_save_path_}image_{pose.translation.x:3.2f}_{pose.translation.y:3.2f}_{pose.translation.z:3.2f}.png", cv_image)



def main():
    rclpy.init()
    patrol = PatrolNode()
    patrol.speech_text(text='正在初始化位置')
    patrol.init_robot_pose()  # 初始化机器人位姿
    patrol.speech_text(text='位置初始化安成')


    while rclpy.ok():
        points = patrol.get_target_points()  # 获取目标点集合
        for point in points:
            x,y,yaw = point[0],point[1],point[2]
            target_pose = patrol.get_pose_by_xyyaw(x, y, yaw)  # 将目标点转换为 PoseStamped 对象
            patrol.speech_text(text=f'正在导航到目标点: {x}, {y}')
            patrol.nav_to_pose(target_pose)  # 导航到目标点
            #记录图像
            patrol.speech_text(text=f'已到达目标点: {x}, {y}，准备记录图像')
            patrol.record_image()
            patrol.speech_text(text=f'图像记录完成')

    rclpy.shutdown()

    #最后为了方便参数的修改，在config里添加一个patrol_config_yaml用来存储巡逻路径的配置。



        
        # self.initial_point_[0], self.initial_point_[1], self.initial_point_[2]))
        #将初始点的 x, y, yaw 转换为 PoseStamped 对象，并设置为导航器的初始位姿
        #self.initial_point_[0] $\rightarrow$ 提取第 1 个元素 $x$（0.0 米）
        # self.initial_point_[1] $\rightarrow$ 提取第 2 个元素 $y$（0.0 米）
        # self.initial_point_[2] $\rightarrow$ 提取第 3 个元素 $yaw$（0.0 弧度）