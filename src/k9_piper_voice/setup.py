import os
from glob import glob
from setuptools import setup, find_packages

package_name = 'k9_piper_voice'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/k9_piper_voice']),
        ('share/k9_piper_voice/launch', ['launch/k9_piper_voice.launch.py']),
        ('share/k9_piper_voice', ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='K-9',
    maintainer_email='K-9@todo.todo',
    description='K-9 Piper TTS Node with ROS2 integration',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'k9_tts_node = k9_piper_voice.k9_tts_node:main',
            'k9_voice_input_node = k9_piper_voice.k9_voice_input_node:main',
            'k9_command_node = k9_piper_voice.k9_command_node:main',
        ],
    },
)
