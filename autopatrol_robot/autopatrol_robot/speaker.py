import rclpy
from rclpy.node import Node
from autopatrol_interfaces.srv import SpeachText
import espeakng

class Speaker(Node):
    def __init__(self,node_name):
        super().__init__(node_name)
        self.speech_service = self.create_service(SpeachText, 'speak_text', self.speak_text_callback)
        self.speaker = espeakng.Speaker()  # 创建一个 eSpeakNG 的语音合成器对象，用于将文本转换为语音。
        self.speaker.voice = 'zh'  # 设置语音合成器的语言为中文。

    def speak_text_callback(self, request, response):
        self.get_logger().info(f'正在朗读 %s' % request.text)  # 记录接收到的文本。
        self.speaker.say(request.text)  # 使用 eSpeakNG 将文本转换为语音并播放。
        response.result = True
        return response  # 返回服务响应对象。

def main(args=None):
    rclpy.init(args=args)  # 初始化 ROS 2 Python 客户端库。
    node = Speaker('speaker')  # 创建一个名为 'speaker' 的 Speaker 节点实例。
    rclpy.spin(node)  # 进入循环，等待并处理服务请求。
    rclpy.shutdown()  # 关闭 ROS 2 Python 客户端库。