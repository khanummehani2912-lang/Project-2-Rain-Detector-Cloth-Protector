from machine import Pin, ADC, PWM
from time import sleep

# Water sensor on GPIO 34
water = ADC(Pin(34))
water.atten(ADC.ATTN_11DB)

# Servo on GPIO 13
servo = PWM(Pin(13), freq=50)

def set_servo(angle):
    duty = int(26 + (angle / 180) * 102)
    servo.duty(duty)

while True:
    rain = water.read()
    print("Rain Sensor:", rain)

    if rain > 0:
        print("Rain Detected - Valve ON")
        set_servo(90)
    else:
        print("No Rain - Valve OFF")
        set_servo(0)

    sleep(1)
