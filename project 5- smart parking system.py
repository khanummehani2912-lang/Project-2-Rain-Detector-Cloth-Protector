from machine import Pin, PWM, I2C
import time

TOTAL_SLOTS = 5
ACTIVE_LEVEL = 0
CROSSING_TIMEOUT = 10000
OPEN_ANGLE = 90
CLOSED_ANGLE = 0
LCD_ADDRESS = None  # Or set to 0x27 / 0x3F

ir1 = Pin(18, Pin.IN)
ir2 = Pin(19, Pin.IN)
servo = PWM(Pin(23), freq=50)
i2c = I2C(0, sda=Pin(21), scl=Pin(22), freq=100000)

# Basic 16x2 PCF8574 LCD driver
class LCD:
    def __init__(self, bus, addr):
        self.bus = bus
        self.addr = addr
        self.bl = 0x08
        time.sleep_ms(50)
        self.nibble(0x30, 0)
        time.sleep_ms(5)
        self.nibble(0x30, 0)
        time.sleep_us(150)
        self.nibble(0x30, 0)
        self.nibble(0x20, 0)
        for cmd in (0x28, 0x0C, 0x06, 0x01):
            self.send(cmd, 0)
        time.sleep_ms(2)

    def nibble(self, data, rs):
        v = (data & 0xF0) | self.bl | rs
        self.bus.writeto(self.addr, bytes([v | 0x04]))
        time.sleep_us(1)
        self.bus.writeto(self.addr, bytes([v]))
        time.sleep_us(50)

    def send(self, data, rs):
        self.nibble(data & 0xF0, rs)
        self.nibble((data << 4) & 0xF0, rs)

    def line(self, row, text):
        self.send(0x80 if row == 0 else 0xC0, 0)
        for ch in text[:16].ljust(16):
            self.send(ord(ch), 1)

addresses = i2c.scan()
print('I2C Devices:', addresses)
if LCD_ADDRESS is None:
    LCD_ADDRESS = next((a for a in addresses
                        if 0x20 <= a <= 0x27 or 0x38 <= a <= 0x3F), None)
if LCD_ADDRESS is None:
    raise RuntimeError('LCD not detected; check I2C wiring')
lcd = LCD(i2c, LCD_ADDRESS)

# Servo pulse: 1 to 2 ms at 50 Hz; adjust for your model

def servo_angle(angle):
    us = 1000 + (angle / 180) * 1000
    servo.duty_u16(int(us * 65535 / 20000))


def open_gate():
    servo_angle(OPEN_ANGLE)


def close_gate():
    servo_angle(CLOSED_ANGLE)

occupied = 0

def display(status=None):
    if status:
        lcd.line(0, status)
        lcd.line(1, 'Free: %d/%d' % (TOTAL_SLOTS - occupied, TOTAL_SLOTS))
    else:
        lcd.line(0, 'Available: %d' % (TOTAL_SLOTS - occupied))
        lcd.line(1, 'Occupied: %d' % occupied)


def detected(pin):
    return pin.value() == ACTIVE_LEVEL

# Wait for a stable sensor state for 40 ms

def stable(pin):
    if not detected(pin):
        return False
    time.sleep_ms(40)
    return detected(pin)


def crossing(entry):
    global occupied
    first, second = (ir1, ir2) if entry else (ir2, ir1)
    if entry and occupied >= TOTAL_SLOTS:
        display('PARKING FULL')
        print('PARKING FULL')
        return
    if not entry and occupied <= 0:
        display('PARKING EMPTY')
        print('PARKING EMPTY')
        return
    display('CAR ENTERING' if entry else 'CAR EXITING')
    open_gate()
    start = time.ticks_ms()
    crossed = False
    clear_since = None
    while time.ticks_diff(time.ticks_ms(), start) < CROSSING_TIMEOUT:
        if not crossed and stable(second):
            crossed = True
        if crossed and not detected(first) and not detected(second):
            if clear_since is None:
                clear_since = time.ticks_ms()
            elif time.ticks_diff(time.ticks_ms(), clear_since) >= 150:
                break
        else:
            clear_since = None
        time.sleep_ms(20)
    else:
        close_gate()
        display('ENTRY TIMEOUT' if entry else 'EXIT TIMEOUT')
        print('Crossing timeout; count unchanged')
        time.sleep_ms(1000)
        return
    occupied += 1 if entry else -1
    close_gate()
    print('Occupied:', occupied, 'Available:', TOTAL_SLOTS - occupied)

close_gate()
display()
print('SMART PARKING SYSTEM READY')
armed = True
try:
    while True:
        if not detected(ir1) and not detected(ir2):
            armed = True
            display()
        elif armed:
            if stable(ir1):
                armed = False
                crossing(True)
            elif stable(ir2):
                armed = False
                crossing(False)
        time.sleep_ms(100)
finally:
    close_gate()
    time.sleep_ms(500)
    servo.deinit()
