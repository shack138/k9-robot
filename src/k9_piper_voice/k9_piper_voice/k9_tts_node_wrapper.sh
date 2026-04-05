#!/bin/bash
source /home/k9/k9_tts_env/bin/activate
exec /home/k9/ros2_jazzy/install/k9_piper_voice/lib/k9_piper_voice/k9_tts_node "$@"
