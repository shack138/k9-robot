import rclpy
from rclpy.node import Node
from std_msgs.msg import String
import serial

class RoboClawNode(Node):
    def __init__(self):
        super().__init__('roboclaw_node')
        self.publisher_ = self.create_publisher(String, 'motor_status', 10)
        self.timer = self.create_timer(1.0, self.timer_callback)
        self.roboclaw = serial.Serial('/dev/ttyACM0', 115200)  # Updated device

        # Log that initialization is complete
        self.get_logger().info("RoboClaw node has started and serial connection established")

    def forward_motor_1(self, speed):
        """Move motor 1 forward with CRC."""
        command = [0x80, 0x00, speed]  # Address, Forward M1, Speed
        packet = self.add_crc(command)  # Add CRC checksum
        self.roboclaw.write(packet)
        self.get_logger().info(f"Motor 1 forward at speed {speed}")

    def backward_motor_2(self, speed):
        """Move motor 2 backward with CRC."""
        command = [0x80, 0x03, speed]  # Address, Backward M2, Speed
        packet = self.add_crc(command)
        self.roboclaw.write(packet)
        self.get_logger().info(f"Motor 2 backward at speed {speed}")

    def stop_motors(self):
        """Stop both motors."""
        self.roboclaw.write(self.add_crc([0x80, 0x00, 0]))  # Stop M1
        self.roboclaw.write(self.add_crc([0x80, 0x02, 0]))  # Stop M2
        self.get_logger().info("Motors stopped")

    def add_crc(self, data):
        """Calculate and append CRC-16 to packet."""
        crc = 0
        for byte in data:
            crc ^= byte << 8
            for _ in range(8):
                if crc & 0x8000:
                    crc = (crc << 1) ^ 0x1021
                else:
                    crc <<= 1
        return bytearray(data + [(crc >> 8) & 0xFF, crc & 0xFF])

    def timer_callback(self):
        """Callback for controlling the motors every second."""
        try:
            # Example: move motor 1 forward at speed 64
            self.forward_motor_1(64)

            # Example: move motor 2 backward at speed 50
            self.backward_motor_2(50)

            msg = String()
            msg.data = "Motors controlled: Motor 1 forward, Motor 2 backward"
            self.publisher_.publish(msg)

        except Exception as e:
            self.get_logger().error(f"Error in timer callback: {e}")

    def read_encoder(self, motor):
        """Read encoder value for the specified motor (M1 or M2)."""
        command = [0x80, 0x10 + motor]  # 0x10 for M1, 0x11 for M2
        packet = self.add_crc(command)
        self.roboclaw.write(packet)

        response = self.roboclaw.read(4)  # 4-byte encoder value
        encoder_value = int.from_bytes(response, byteorder='big', signed=True)
        self.get_logger().info(f"Encoder {motor} value: {encoder_value}")
        return encoder_value

def main():
    rclpy.init(args=None)
    node = RoboClawNode()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info("Keyboard interrupt received, stopping motors...")
    except Exception as e:
        node.get_logger().error(f"Unexpected error: {e}")
    finally:
        node.stop_motors()  # Stop motors on shutdown
        node.destroy_node()
        rclpy.shutdown()
        node.get_logger().info("RoboClaw node shut down cleanly")
        sys.exit(0)  # Ensure a clean exit


if __name__ == '__main__':
    main()
