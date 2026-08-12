#include "rclcpp/rclcpp.hpp"
#include "rclcpp_action/rclcpp_action.hpp" // 导入 ROS 2 的 C++ Action 客户端库
#include "nav2_msgs/action/navigate_to_pose.hpp"

using NavigationAction = nav2_msgs::action::NavigateToPose;

class NavToPoseClient : public rclcpp::Node {
public:
    using NavigationActionClient = rclcpp_action::Client<NavigationAction>; // 定义导航动作客户端类型
    using NavigationActionGoalHandle = rclcpp_action::ClientGoalHandle<NavigationAction>; // 定义导航动作目标句柄类型

    NavToPoseClient() : Node("nav_to_pose_client") {
        // 创建导航动作客户端
        action_client_ = rclcpp_action::create_client<NavigationAction>(this, "navigate_to_pose");
    }

    void sendGoal() {
        // 等待导航动作服务器上线，等待时间为 5s
        while (!action_client_->wait_for_action_server(std::chrono::seconds(5))) {
            RCLCPP_INFO(get_logger(), "等待 Action 服务上线。");
        }

        // 设置导航目标点
        auto goal_msg = NavigationAction::Goal();
        goal_msg.pose.header.frame_id = "map"; // 设置目标点的坐标系为地图坐标系
        goal_msg.pose.pose.position.x = 2.0f;  // 设置目标点的 x 坐标为 2.0
        goal_msg.pose.pose.position.y = 2.0f;  // 设置目标点的 y 坐标为 2.0

        auto send_goal_options = rclcpp_action::Client<NavigationAction>::SendGoalOptions();

        // 设置请求目标结果回调函数
        send_goal_options.goal_response_callback =
            [this](NavigationActionGoalHandle::SharedPtr goal_handle) {
                if (goal_handle) {
                    RCLCPP_INFO(get_logger(), "目标点已被服务器接收");
                }
            };

        // 设置移动过程反馈回调函数
        send_goal_options.feedback_callback =
            [this](NavigationActionGoalHandle::SharedPtr goal_handle,
                   const std::shared_ptr<const NavigationAction::Feedback> feedback) {
                (void)goal_handle; // 假装调用，避免 warning: unused
                RCLCPP_INFO(this->get_logger(), "反馈剩余距离: %f", feedback->distance_remaining);
            };

        // 设置执行结果回调函数
        send_goal_options.result_callback =
            [this](const NavigationActionGoalHandle::WrappedResult & result) {
                if (result.code == rclcpp_action::ResultCode::SUCCEEDED) {
                    RCLCPP_INFO(this->get_logger(), "处理成功！");
                }
            };

        // 发送目标点
        action_client_->async_send_goal(goal_msg, send_goal_options);
    }

private:
    NavigationActionClient::SharedPtr action_client_;
};

int main(int argc, char ** argv) {
    rclcpp::init(argc, argv);
    auto node = std::make_shared<NavToPoseClient>();
    node->sendGoal();
    rclcpp::spin(node);
    rclcpp::shutdown();
    return 0;
}







//rclcpp_action::Client<NavigationAction>
//这是 ROS 2 C++ 官方提供的 Action 客户端核心模板类
//<NavigationAction>这个类是一个动作消息类型，包含了导航到目标位姿所需的参数和结果。

//ClientGoalHandleROS 2 C++ 中专门给客户端使用的类，只有查询状态和发起取消请求的权限。
//<NavigationAction>加上这个就是查询和取消导航的权限

// action_client_ = rclcpp_action::create_client<NavigationAction>(this, "navigate_to_pose");
// 当 Nav2 导航栈（bt_navigator 节点）启动时，它会在后台注册一个名为 "navigate_to_pose" 的 Action 接口。
// 你的 C++ 代码通过 create_client(this, "navigate_to_pose") 传入这个名字，就像在打电话时输入对方的手机号一样，目的是建立与 Nav2 服务端的连接。
