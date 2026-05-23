#!/usr/bin/env python3

import os
import re
import subprocess
import tempfile
import wave

import numpy as np
import rclpy
import sounddevice as sd
from rclpy.node import Node
from std_msgs.msg import String


class K9VoiceInputNode(Node):
    def __init__(self):
        super().__init__('k9_voice_input_node')

        self.publisher = self.create_publisher(String, 'voice_input', 10)

        # Mic settings
        self.mic_device = 2          # camera mic from sounddevice query
        self.sample_rate = 16000
        self.channels = 1
        self.record_seconds = 5

        # Whisper settings
        self.whisper_dir = "/home/k9/whisper.cpp"
        self.whisper_bin = os.path.join(self.whisper_dir, "build/bin/whisper-cli")
        self.whisper_model = os.path.join(self.whisper_dir, "models/ggml-base.en.bin")

        self.get_logger().info("K9VoiceInputNode is running.")
        self.get_logger().info("Press ENTER in this terminal to record and transcribe.")

    def record_audio(self, wav_path: str) -> bool:
        self.get_logger().info("Recording audio...")

        try:
            audio = sd.rec(
                int(self.record_seconds * self.sample_rate),
                samplerate=self.sample_rate,
                channels=self.channels,
                dtype='int16',
                device=self.mic_device
            )
            sd.wait()

            with wave.open(wav_path, 'wb') as wf:
                wf.setnchannels(self.channels)
                wf.setsampwidth(2)  # int16 = 2 bytes
                wf.setframerate(self.sample_rate)
                wf.writeframes(audio.tobytes())

            self.get_logger().info("Recording complete.")
            return True

        except Exception as e:
            self.get_logger().error(f"Recording failed: {e}")
            return False

    def transcribe_audio(self, wav_path: str) -> str:
        cmd = [
            self.whisper_bin,
            "-m", self.whisper_model,
            "-f", wav_path
        ]

        self.get_logger().info("Starting Whisper transcription...")

        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=True
            )
            output = result.stdout

            transcript_lines = []
            for line in output.splitlines():
                if re.match(r'^\[\d{2}:\d{2}:\d{2}\.\d{3} -->', line):
                    cleaned = re.sub(
                        r'^\[\d{2}:\d{2}:\d{2}\.\d{3} --> .*?\]\s*',
                        '',
                        line
                    ).strip()
                    if cleaned:
                        transcript_lines.append(cleaned)

            return " ".join(transcript_lines).strip()

        except subprocess.CalledProcessError as e:
            self.get_logger().error(f"Transcription failed: {e.stderr.strip()}")
            return ""

    def run_once(self):
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            wav_path = tmp.name

        try:
            if not self.record_audio(wav_path):
                return

            transcript = self.transcribe_audio(wav_path)

            if transcript:
                self.get_logger().info(f"Recognized: {transcript}")
                msg = String()
                msg.data = transcript
                self.publisher.publish(msg)
                self.get_logger().info("Published transcript to /voice_input")
            else:
                self.get_logger().warn("No transcript recognized.")

        finally:
            if os.path.exists(wav_path):
                os.remove(wav_path)


def main(args=None):
    rclpy.init(args=args)
    node = K9VoiceInputNode()

    try:
        while rclpy.ok():
            input("Press ENTER to record a voice command...")
            node.run_once()
    except KeyboardInterrupt:
        pass
    finally:
        if rclpy.ok():
            node.destroy_node()
            rclpy.shutdown()


if __name__ == '__main__':
    main()
