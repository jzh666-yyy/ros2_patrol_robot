import rclpy 
from geometry_msgs.msg import PoseStamped, Pose
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult
from tf2_ros import TransformListener, Buffer
from tf_transformations import euler_from_quaternion, quaternion_from_euler
from rclpy.duration import Duration
from autopatrol_interfaces.srv import SpeachText

import cv2
from sensor_msgs.msg import Image
from cv_bridge import CvBridge


class PatrolNode(BasicNavigator):
    def __init__(self, node_name='patrol_node'):
        super().__init__(node_name)
        self.declare_parameter('initial_point', [0.0, 0.0, 0.0])
        self.declare_parameter('target_points', [0.0, 0.0, 0.0, 1.0, -3.0, 1.57])  
        self.initial_point_ = self.get_parameter('initial_point').value
        self.target_points_ = self.get_parameter('target_points').value

        self.buffer_ = Buffer() 
        self.listener = TransformListener(self.buffer_, self) 
        self.speak_client_ = self.create_client(SpeachText, 'speak_text')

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

    

    def get_pose_by_xyyaw(self, x, y, yaw):
        """
        通过 x, y, yaw 生成 PoseStamped 对象
        """
        pose = PoseStamped()
        pose.header.frame_id = "map"
        pose.header.stamp = self.get_clock().now().to_msg()
        pose.pose.position.x = float(x)
        pose.pose.position.y = float(y)
        rotation = quaternion_from_euler(0, 0, yaw)
        pose.pose.orientation.x = rotation[0]
        pose.pose.orientation.y = rotation[1]
        pose.pose.orientation.z = rotation[2]
        pose.pose.orientation.w = rotation[3]
        return pose

    def init_robot_pose(self):
        """
        初始化机器人位姿
        """
        self.initial_point_ = self.get_parameter('initial_point').value
        self.setInitialPose(self.get_pose_by_xyyaw(
            self.initial_point_[0], self.initial_point_[1], self.initial_point_[2]))
        self.waitUntilNav2Active()

    def get_target_points(self):
        """
        通过参数值获取目标点集合
        """
        points = []
        self.target_points_ = self.get_parameter('target_points').value
        if len(self.target_points_) % 3 != 0:
            self.get_logger().warn('target_points 参数长度不是 3 的倍数，末尾无效数据将被忽略')
        for index in range(0, len(self.target_points_) // 3):
            x = self.target_points_[index * 3]
            y = self.target_points_[index * 3 + 1]
            yaw = self.target_points_[index * 3 + 2]
            points.append(self.get_pose_by_xyyaw(x, y, yaw))
            self.get_logger().info(f'获取目标点 {index}->({x},{y},{yaw})')
        return points

    def nav_to_pose(self, target_pose):
        """
        导航到指定的 PoseStamped 位置
        """
        self.waitUntilNav2Active()
        result = self.goToPose(target_pose)
        while not self.isTaskComplete():
            feedback = self.getFeedback()
            if feedback:
                self.get_logger().info(
                    f'预计: {Duration.from_msg(feedback.estimated_time_remaining).nanoseconds / 1e9} 秒后到达目标点'
                )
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
                tf = self.buffer_.lookup_transform(
                    'map', 'base_footprint', rclpy.time.Time(seconds=0),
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

    def speech_text(self, text):
        """
        调用语音服务接口，将文本转换为语音并播放
        """
        while not self.speak_client_.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('等待语音服务接口上线...')

        request = SpeachText.Request()
        request.text = text
        future = self.speak_client_.call_async(request)
        rclpy.spin_until_future_complete(self, future)
        if future.result() is not None:
            if future.result().result:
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
    patrol.init_robot_pose()
    patrol.speech_text(text='位置初始化完成')

    while rclpy.ok():
        target_poses = patrol.get_target_points()
        for target_pose in target_poses:
            x = target_pose.pose.position.x
            y = target_pose.pose.position.y
            patrol.speech_text(text=f'正在导航到目标点: {x}, {y}')
            patrol.nav_to_pose(target_pose)
            #记录图像
            patrol.speech_text(text=f'已到达目标点: {x}, {y}，准备记录图像')
            patrol.record_image()
            patrol.speech_text(text=f'图像记录完成')

    rclpy.shutdown()