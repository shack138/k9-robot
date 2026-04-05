import os
import subprocess
import struct
import tempfile

class PiperVoice:
    def __init__(self, model_path):
        self.model_path = model_path
        self.config = self._load_config(model_path)

    @classmethod
    def load(cls, model_path):
        return cls(model_path)

    def _load_config(self, model_path):
        # Hardcoded sample rate for now
        return type("Config", (object,), {"sample_rate": 22050})

    def synthesize_stream_raw(self, text):
        cmd = [
            "/home/k9/piper/build/piper",
            "--model", self.model_path,
            "--output-raw",
            "--length-scale", "1.0",
            "--noise-scale", "0.667",
            "--noise-w", "0.8",
        ]

        with subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as proc:
            proc.stdin.write(text.encode("utf-8"))
            proc.stdin.close()

            while True:
                header = proc.stdout.read(4)
                if not header:
                    break
                (length,) = struct.unpack("<I", header)
                data = proc.stdout.read(length)
                if not data:
                    break
                yield data
