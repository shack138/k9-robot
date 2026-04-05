from setuptools import setup

package_name = 'k9_face_detection'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='K-9',
    maintainer_email='k9@example.com',
    description='Face detection node for K-9 robot',
    license='MIT',
    entry_points={
        'console_scripts': [
            'face_detector = k9_face_detection.face_detector:main',
        ],
    },
)
