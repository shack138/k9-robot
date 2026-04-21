#!/usr/bin/env python3

import threading
import numpy as np
import rclpy
import sounddevice as sd

from queue import Queue, Empty
from rclpy.node import Node
from std_msgs.msg import String, Bool

from k9_piper_voice.voice import PiperVoice


class K9TTSNode(Node):
    def __init__(self):
        super().__init__('k9_tts_node')

        model_path = "/home/k9/ros2_jazzy/src/k9_piper_voice/k9_piper_voice/k9_2449_model.onnx"
        self.voice = PiperVoice.load(model_path)
        self.get_logger().info(f"Voice sample rate: {self.voice.config.sample_rate}")

        self.subscription = self.create_subscription(
            String,
            'tts_input',
            self.tts_callback,
            10
        )

        self.publisher = self.create_publisher(Bool, 'is_talking', 10)

        self.text_queue = Queue()
        self.interrupt_event = threading.Event()
        self.queue_lock = threading.Lock()

        self.worker_thread = threading.Thread(target=self.process_queue, daemon=True)
        self.worker_thread.start()

        self.get_logger().info('K9TTSNode is running.')

    def tts_callback(self, msg):
        text = msg.data.strip()
        if not text:
            return

        if text.startswith("!!"):
            text = text[2:].strip()
            self.get_logger().info(f"Interrupt received: '{text}'")

            with self.queue_lock:
                self.interrupt_event.set()
                while not self.text_queue.empty():
                    try:
                        self.text_queue.get_nowait()
                        self.text_queue.task_done()
                    except Empty:
                        break
                self.text_queue.put(text)
        else:
            self.text_queue.put(text)

    def process_queue(self):
        output_rate = 48000

        try:
            stream = sd.OutputStream(
                samplerate=output_rate,
                channels=2,
                dtype='int16',
                device=0
            )
            stream.start()
        except Exception as e:
            self.get_logger().error(f"Failed to start audio stream: {e}")
            return

        while rclpy.ok():
            text = self.text_queue.get()
            self.publish_status(True)
            self.interrupt_event.clear()

            try:
                for audio_bytes in self.voice.synthesize_stream_raw(text):
                    if self.interrupt_event.is_set():
                        self.get_logger().info("Speech interrupted.")
                        break

                    int_data = np.frombuffer(audio_bytes, dtype=np.int16)

                    in_len = len(int_data)
                    if in_len > 0 and self.voice.config.sample_rate != output_rate:
                        out_len = int(in_len * output_rate / self.voice.config.sample_rate)
                        x_old = np.linspace(0, 1, in_len, endpoint=False)
                        x_new = np.linspace(0, 1, out_len, endpoint=False)
                        resampled = np.interp(x_new, x_old, int_data).astype(np.int16)
                    else:
                        resampled = int_data

                    stereo_data = np.column_stack((resampled, resampled))
                    stream.write(stereo_data)

            except Exception as e:
                self.get_logger().error(f"TTS error: {e}")

            self.publish_status(False)
            self.text_queue.task_done()

        stream.stop()
        stream.close()

    def publish_status(self, is_talking):
        msg = Bool()
        msg.data = is_talking
        self.publisher.publish(msg)
        self.get_logger().info(f"Talking: {is_talking}")


def main(args=None):
    rclpy.init(args=args)
    node = K9TTSNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
