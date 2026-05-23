#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from std_msgs.msg import String


class K9CommandNode(Node):
    def __init__(self):
        super().__init__('k9_command_node')

        self.subscription = self.create_subscription(
            String,
            'voice_input',
            self.voice_callback,
            10
        )

        self.publisher = self.create_publisher(
            String,
            'tts_input',
            10
        )

        self.get_logger().info("K9 Command Node is running.")

    def voice_callback(self, msg):
        text = msg.data.lower()
        self.get_logger().info(f"Heard: {text}")

        response = None

        # Simple commands
        if "status" in text:
            response = "All systems operational."

        elif "hello" in text:
            response = "Greetings, Master."

        elif "identify" in text:
            response = "I am K-9, your robotic companion."

        elif "time" in text:
            response = "Time perception is relative."

        # Default fallback
        if response is None:
            response = "Command not recognized."

        out = String()
        out.data = response
        self.publisher.publish(out)


def main(args=None):
    rclpy.init(args=args)
    node = K9CommandNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
