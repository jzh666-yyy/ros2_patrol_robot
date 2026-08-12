from geometry_msgs.msg import PoseStamped
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult
import rclpy
from rclpy.duration import Duration

def main():
    rclpy.init()
    navigator = BasicNavigator()  #启动导航
    navigator.waitUntilNav2Active()  # 等待导航可用状态,即等待AMCL、Planner、Controller等所有生命周期节点都变成了Active，整个系统完全就绪后，代码才会继续往下走。




    # 设置目标点的坐标
    goal_pose = PoseStamped()
    goal_pose.header.frame_id = "map"
    goal_pose.header.stamp = navigator.get_clock().now().to_msg()

    # Set the goal position and orientation (example values)
    goal_pose.pose.position.x = 1.0
    goal_pose.pose.position.y = 0.5
    goal_pose.pose.orientation.w = 1.0

    # 发送目标点给导航器
    navigator.goToPose(goal_pose)  

    # 并且反馈结果
    while not navigator.isTaskComplete():
        feedback = navigator.getFeedback()
        navigator.get_logger().info(
            f'预计: {Duration.from_msg(feedback.estimated_time_remaining).nanoseconds / 1e9} 秒后到达目标点'
        )
        #超时自动取消
        if Duration.from_msg(feedback.navigation_time) > Duration(seconds=600.0):
            navigator.cancelTask()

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

#函数总结
#goToPose()：发送目标点给导航器，导航器会自动规划路径并控制机器人移动到目标点。
#isTaskComplete()：检查导航任务是否完成，如果完成则返回True，否则返回False
#getFeedback()：获取导航任务的反馈信息，包括预计到达目标点的剩余时间和导航时间等。
#cancelTask()：取消当前的导航任务。
#getResult()：获取导航任务的最终结果，包括导航成功、导航取消、导航失败等状态。