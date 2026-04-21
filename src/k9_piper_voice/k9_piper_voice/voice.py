import subprocess


class PiperVoice:
    def __init__(self, model_path):
        self.model_path = model_path
        self.config = self._load_config(model_path)

    @classmethod
    def load(cls, model_path):
        return cls(model_path)

    def _load_config(self, model_path):
        # Hardcoded sample rate for current K-9 model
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

        proc = subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL
        )

        try:
            proc.stdin.write((text + "\n").encode("utf-8"))
            proc.stdin.close()

            chunk_size = 4096
            while True:
                data = proc.stdout.read(chunk_size)
                if not data:
                    break
                yield data
        finally:
            proc.stdout.close()
            proc.wait()
