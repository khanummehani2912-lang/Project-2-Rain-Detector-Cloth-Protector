from machine import Pin, PWM
from time import sleep, sleep_ms

# IR sensors (active LOW)
ir_entry = Pin(18, Pin.IN, Pin.PULL_UP)
ir_exit = Pin(19, Pin.IN, Pin.PULL_UP)

# Servo motor
servo_pin = Pin(23)
servo = PWM(servo_pin, freq=50)

# Five parking indicator LEDs
leds = [
    Pin(25, Pin.OUT),
    Pin(26, Pin.OUT),
    Pin(27, Pin.OUT),
    Pin(32, Pin.OUT),
    Pin(33, Pin.OUT)
]

# Parking capacity and initial count
max_slots = 5
occupied = 0


def move_gate(angle):
    # Duty values for approximately 0 to 180 degrees
    duty = int((angle / 180) * 102 + 26)
    servo.duty(duty)
    sleep_ms(600)
    servo.duty(0)


def update_leds():
    for i in range(max_slots):
        leds[i].value(1 if i < occupied else 0)

    available = max_slots - occupied

    if occupied == max_slots:
        print("PARKING FULL | Occupied: 5 | Available: 0")
    else:
        print("Occupied:", occupied, "| Available:", available)


def open_and_close_gate():
    move_gate(90)       # Open gate
    sleep(2)            # Keep gate open for 2 seconds
    move_gate(0)        # Close gate


# Start with the gate closed and all LEDs updated
move_gate(0)
update_leds()

print("SMART PARKING SYSTEM STARTED")

while True:

    # ENTRY DETECTION
    if ir_entry.value() == 0:
        sleep_ms(100)   # Basic debounce
        if ir_entry.value() == 0:

            if occupied < max_slots:
                occupied += 1
                update_leds()
                open_and_close_gate()
            else:
                print("PARKING FULL - GATE NOT OPENED")
                sleep(1.5)

            # Wait until the entry sensor is released
            while ir_entry.value() == 0:
                sleep_ms(50)

            sleep_ms(500)

    # EXIT DETECTION
    if ir_exit.value() == 0:
        sleep_ms(100)   # Basic debounce
        if ir_exit.value() == 0:

            if occupied > 0:
                occupied -= 1
                update_leds()
                open_and_close_gate()

            # Wait until the exit sensor is released
            while ir_exit.value() == 0:
                sleep_ms(50)

            sleep_ms(500)

    sleep_ms(50)
