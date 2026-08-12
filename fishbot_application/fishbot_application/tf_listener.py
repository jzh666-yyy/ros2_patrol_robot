import rclpy
from rclpy.node import Node
from tf2_ros import TransformListener, Buffer   #导入tf的储存单元
from tf_transformations import euler_from_quaternion #导入四元数欧转拉角的函数


class TFListener(Node):

    def __init__(self):
        super().__init__('tf_listener')
        self.buffer_= Buffer() 
        self.listener = TransformListener(self.buffer_,self) #TransformListener创建一个监听器，
                                                                #buffer是监听器的一个要传递的东西
        self.timer_ = self.create_timer( 1, self.get_transform)

    def get_transform(self):
        try:
            result = self.buffer_.lookup_transform('map','base_footprint',                       #前两参数是目标位置和源位置
                                       rclpy.time.Time(seconds=0),rclpy.time.Duration(seconds=1))       #后面的参数是rclpy.time.Time(seconds=0),获取几秒内的位置信息
                                                                                                        #rclpy.time.Duration(second=1)最晚等待多少秒
            transform = result.transform
            rotation_euler = euler_from_quaternion([
                transform.rotation.x,
                transform.rotation.y,
                transform.rotation.z,
                transform.rotation.w
            ])
            self.get_logger().info(f'平移：{transform.translation},旋转四元数：{transform.rotation},旋转欧拉角：{rotation_euler}')
        
        except Exception as e:
            self.get_logger().warn(f'不能够获取坐标变换，原因：{str(e)}')



def main():
    rclpy.init()
    tf_listener1 = TFListener()
    rclpy.spin(tf_listener1)
    rclpy.shutdown()
