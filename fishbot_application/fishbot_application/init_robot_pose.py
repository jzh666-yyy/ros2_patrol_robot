from geometry_msgs.msg import PoseStamped
from nav2_simple_commander.robot_navigator import BasicNavigator
import rclpy

def main():
    rclpy.init()
    navigator = BasicNavigator()

    # Create a PoseStamped message for the initial pose 位姿设置
    initial_pose = PoseStamped()      
    initial_pose.header.frame_id = "map"   
    initial_pose.header.stamp = navigator.get_clock().now().to_msg()
    
    # Set the initial position and orientation (example values)
    initial_pose.pose.position.x = 0.0
    initial_pose.pose.position.y = 0.0
    initial_pose.pose.orientation.w = 1.0

    # Set the initial pose in the navigator
    navigator.setInitialPose(initial_pose)
    navigator.waitUntilNav2Active()  # 等待导航可用状态
    #setInitialPose()：只是把坐标发给了 AMCL，AMCL 
    # 收到后需要几百毫秒进行内部计算并激活 map -> odom 的 TF 坐标树。
    # waitUntilNav2Active()：会在后台不断轮询检查 AMCL、Planner、Controller 
    # 等所有生命周期节点是否都变成了 Active。只有当整个系统完全就绪后，
    # 代码才会继续往下走。

    rclpy.spin(navigator)
    rclpy.shutdown()