import serial
import time

# Open the serial port
roboclaw = serial.Serial('/dev/ttyACM0', 115200)

def forward_motor1(speed):
    address = 0x80
    command = 0  # M1 forward
    checksum = (address + command + speed) & 0x7F
    roboclaw.write(bytes([address, command, speed, checksum]))

while True:
    forward_motor1(64)
    print("Sending M1 forward at speed 64")
    time.sleep(1)
