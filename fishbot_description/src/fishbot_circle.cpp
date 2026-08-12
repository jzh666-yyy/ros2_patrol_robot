#include "rclcpp/rclcpp.hpp"
#include "geometry_msgs/msg/twist.hpp"
#include <chrono>

using namespace std::chrono_literals;

class FishbotCircle : public rclcpp::Node
{
private:
    rclcpp::TimerBase::SharedPtr timer_;
    rclcpp::Publisher<geometry_msgs::msg::Twist>::SharedPtr publisher_;
    
    
public:
    explicit FishbotCircle(const std::string& node_name) : Node(node_name)
    {
    publisher_ = this->create_publisher<geometry_msgs::msg::Twist>("/cmd_vel",10);

    timer_ = this->create_wall_timer(1000ms, std::bind(&FishbotCircle::timer_callback,this));

    }

private:
    void timer_callback()
    {
        auto msg = geometry_msgs::msg::Twist();
        msg.linear.x = 1;
        msg.angular.z = 0.5;
        publisher_->publish(msg);

    }

};
int main (int argc, char *argv[])
{
    rclcpp::init(argc,  argv);
    auto node = std::make_shared<FishbotCircle>("fishbot_circle");
    rclcpp::spin(node);
    rclcpp::shutdown();
    return 0;
}