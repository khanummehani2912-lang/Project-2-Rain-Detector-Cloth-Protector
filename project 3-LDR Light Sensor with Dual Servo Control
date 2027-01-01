from machine import Pin, ADC, PWM
from time import sleep

# LDR analog sensor
ldr = ADC(Pin(34))
ldr.atten(ADC.ATTN_11DB)
ldr.width(ADC.WIDTH_12BIT)

# Single servo motor
servo = PWM(Pin(18), freq=50)

# Light threshold
THRESHOLD = 1500

# Set servo angle
def set_servo(angle):

    min_duty = 1638
    max_duty = 8191

    duty = int(
        min_duty +
        (angle / 180) * (max_duty - min_duty)
    )

    servo.duty_u16(duty)


print("LDR AND SINGLE SERVO SYSTEM STARTED")

while True:

    # Read light level
    ldr_value = ldr.read()

    print("LDR Value:", ldr_value)

    if ldr_value < THRESHOLD:

        print("LOW LIGHT DETECTED")

        set_servo(0)

        print("Servo Position: 0 degrees")

    else:

        print("BRIGHT LIGHT DETECTED")

        set_servo(90)

        print("Servo Position: 90 degrees")

    print("--------------------------")

    sleep(0.5)
