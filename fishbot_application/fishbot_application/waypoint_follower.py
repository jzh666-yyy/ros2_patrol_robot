from geometry_msgs.msg import PoseStamped
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult
import rclpy
from rclpy.duration import Duration
def main():
    rclpy.init()
    navigator = BasicNavigator()  #启动导航
    navigator.waitUntilNav2Active()  # 等待导航可用状态,即等待AMCL、Planner、Controller等所有生命周期节点都变成了Active，整个系统完全就绪后，代码才会继续往下走。
    #创建多个目标点的列表
    goal_poses = []
    goal_pose1 = PoseStamped()
    goal_pose1.header.frame_id = "map"
    goal_pose1.header.stamp = navigator.get_clock().now().to_msg()
    goal_pose1.pose.position.x = 0.0
    goal_pose1.pose.position.y = 0.0
    goal_pose1.pose.orientation.w = 1.0
    goal_poses.append(goal_pose1)

    goal_pose2 = PoseStamped()
    goal_pose2.header.frame_id = "map"
    goal_pose2.header.stamp = navigator.get_clock().now().to_msg()
    goal_pose2.pose.position.x = 1.0
    goal_pose2.pose.position.y = -3.0
    goal_pose2.pose.orientation.w = 1.0
    goal_poses.append(goal_pose2)

    goal_pose3 = PoseStamped()
    goal_pose3.header.frame_id = "map"
    goal_pose3.header.stamp = navigator.get_clock().now().to_msg()
    goal_pose3.pose.position.x = 2.0
    goal_pose3.pose.position.y = -3.0
    goal_pose3.pose.orientation.w = 1.0
    goal_poses.append(goal_pose3)

    #调用路点导航服务
    navigator.followWaypoints(goal_poses)
    #判断结束获取反馈
    while not navigator.isTaskComplete():
            feedback = navigator.getFeedback()
            navigator.get_logger().info(
                f'当前编号: {feedback.current_waypoint}'
            )

    #最终结果判断
    result = navigator.getResult()
    if result == TaskResult.SUCCEEDED:
        navigator.get_logger().info('导航成功，已到达目标点')

    elif result == TaskResult.CANCELED:
            navigator.get_logger().warn('导航已取消')

    elif result == TaskResult.FAILED:
        navigator.get_logger().error('导航失败，未能到达目标点')

    else:
        navigator.get_logger().error('导航结果：返回状态无效')