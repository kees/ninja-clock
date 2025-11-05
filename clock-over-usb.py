#!/usr/bin/env python3
"""
USB-controlled Clock for Adafruit NeoPixel Trinkey
Sends commands from host to Trinkey over USB serial
"""

import time
import serial
import serial.tools.list_ports
from datetime import datetime
import random

BRIGHTNESS = 0.5
BRIGHTNESS = 1.0

DEBUG_LAYOUT = False
DEBUG_LEDS = True

# Configuration
# 4 digits, 7 segments per digit, 8 leds per segment, plus colon LEDs
DIGITS = 4
SEGMENT_LEDS = 8
NUM_PIXELS = (DIGITS * (7 * SEGMENT_LEDS)) + 2 # 226

def find_trinkey():
    """Find the Trinkey's serial port"""
    ports = serial.tools.list_ports.comports()
    for port in ports:
        # CircuitPython devices typically show up with these identifiers
        if 'Trinkey' in port.description or 'CircuitPython' in port.description:
            return port.device
        # Adafruit VID
        if port.vid == 0x239A:
            return port.device
    return None

def set_pixel(ser, index, color):
    """Set a single pixel color with optional per-pixel brightness"""
    if DEBUG_LEDS:
        print(f"{index} -> {color}")
    (r, g, b) = color
    command = f"{index},{r},{g},{b}\n"
    ser.write(command.encode())

def show_pixels(ser):
    """Update the display"""
    ser.write(b"SHOW\n")

def clear_pixels(ser):
    """Clear all pixels"""
    ser.write(b"CLEAR\n")

current_frame = [(0, 0, 0) for _ in range(NUM_PIXELS)]
next_frame    = [(0, 0, 0) for _ in range(NUM_PIXELS)]

def push_segment(idx, color):
    global next_frame
    for i in range(SEGMENT_LEDS):
        if color != (0, 0, 0):
            color = (random.randint(128, 255), random.randint(128, 255), random.randint(128, 255))
        next_frame[idx+i] = color
    return idx + SEGMENT_LEDS 

def push_dot(idx, color):
    global next_frame
    next_frame[idx] = color
    idx = idx + 1
    if DEBUG_LAYOUT:
        print(f"\tafter dot: {idx}")
    return idx 

def push_number(idx, color, value, high_dot=None, low_dot=None):
    if DEBUG_LAYOUT:
        print(f"want {value}")
    segment = [False for _ in range(7)]
    if value == 0:
        segment = [True for _ in range(7)]
        segment[0] = False
    elif value == 1:
        segment[3] = True
        segment[4] = True
    elif value == 2:
        segment[2] = True
        segment[3] = True
        segment[0] = True
        segment[6] = True
        segment[5] = True
    elif value == 3:
        segment[2] = True
        segment[3] = True
        segment[0] = True
        segment[4] = True
        segment[5] = True
    elif value == 4:
        segment[0] = True
        segment[1] = True
        segment[3] = True
        segment[4] = True
    elif value == 5:
        segment[2] = True
        segment[1] = True
        segment[0] = True
        segment[4] = True
        segment[5] = True
    elif value == 6:
        segment = [True for _ in range(7)]
        segment[3] = False
    elif value == 7:
        segment[2] = True
        segment[3] = True
        segment[4] = True
    elif value == 8:
        segment = [True for _ in range(7)]
    elif value == 9:
        segment = [True for _ in range(7)]
        segment[6] = False
    elif value == ' ':
        # All off
        pass
    else:
        # Whoops
        raise

    for i in range(7):
        wanted = color
        if not segment[i]:
            wanted = (0, 0, 0)
        idx = push_segment(idx, wanted)
        if i == 1 and high_dot != None:
            idx = push_dot(idx, high_dot)
        if i == 4 and low_dot != None:
            idx = push_dot(idx, low_dot)
        if DEBUG_LAYOUT:
            print(f"\tafter segment: {idx}")
    return idx

def make_color(r, g, b):
    #if not (r == 0 and g == 0 and b == 0):
    #    r = random.randint(128, 255)
    #    g = random.randint(128, 255)
    #    b = random.randint(128, 255)
    return (int(r * BRIGHTNESS), int(g * BRIGHTNESS), int(b * BRIGHTNESS))

def push_digits(high_left, high_right, dl, dh, low_left, low_right):
    
    color = make_color(0, 255, 0)
    #dot_color = make_color(255, 0, 0)
    dot_color = make_color(255, 255, 255)
    if dh:
        high_color = dot_color
    else:
        high_color = make_color(0, 0, 0)
    if dl:
        low_color = dot_color
    else:
        low_color = make_color(0, 0, 0)

    idx = 0
    idx = push_number(idx, color, low_right)
    idx = push_number(idx, color, low_left, high_dot=high_color)
    idx = push_number(idx, color, high_right, low_dot=low_color)
    idx = push_number(idx, color, high_left)


def push_12hour_min_blink(now):
    high = now.hour
    low = now.minute
    dot = now.microsecond < 500_000
    dot_low = dot
    dot_high = dot
    if high == 0 or high >= 12:
        # For pm, blink only top
        dot_low = True
        if high > 12:
            high = high - 12
    else:
        # For am, blink only bottom
        dot_high = True
    # FIXME: disabled blink
    #dot_high = True
    #dot_low = True

    low_right = low % 10
    low_left  = low // 10
    high_right = high % 10
    high_left  = high // 10

    if high_left == 0:
        high_left = ' '

    push_digits(high_left, high_right, dot_low, dot_high, low_left, low_right)

def push_24hour_min_blink(now):
    high = now.hour
    low = now.minute
    #dot = now.second % 2 == 0
    dot = now.microsecond < 500_000

    low_right = low % 10
    low_left  = low // 10
    high_right = high % 10
    high_left  = high // 10

    if high_left == 0:
        high_left = ' '

    push_digits(high_left, high_right, dot, dot, low_left, low_right)

def push_min_sec(now):
    high = now.minute
    low = now.second

    low_right = low % 10
    low_left  = low // 10
    high_right = high % 10
    high_left  = high // 10

    dot = now.microsecond < 500_000

    push_digits(high_left, high_right, dot, dot, low_left, low_right)

def push_sec_ms(now):
    high = now.second
    low = now.microsecond // 10000

    low_right = low % 10
    low_left  = low // 10
    high_right = high % 10
    high_left  = high // 10

                                             #V
    push_digits(high_left, high_right, True, False, low_left, low_right)

def update_hardware(ser):
    global current_frame
    global next_frame
    for led in range(len(current_frame)):
        if next_frame[led] != current_frame[led]:
            set_pixel(ser, led, next_frame[led])
    show_pixels(ser)
    current_frame = next_frame.copy()

def main():
    """Main loop for rotating rainbow pattern"""
    print("Looking for NeoPixel Trinkey...")
    
    port = find_trinkey()
    if not port:
        print("Trinkey not found!")
        print("\nManual connection:")
        print("If your Trinkey is connected, specify the port manually:")
        print("  Example: /dev/ttyACM0")
        print("\nAvailable ports:")
        for p in serial.tools.list_ports.comports():
            print(f"  {p.device}: {p.description}")
        return
    
    print(f"Found Trinkey on {port}")
    
    try:
        # Open serial connection
        # CircuitPython uses 115200 baud by default
        ser = serial.Serial(port, 115200, timeout=1)
        time.sleep(0.5)  # Wait for connection to stabilize
        
        # Clear any startup messages
        ser.reset_input_buffer()
        
        print(f"Driving {NUM_PIXELS} pixels")
        print("Press Ctrl+C to exit")

        try:
            while True:
                push_12hour_min_blink(datetime.now())
                #push_24hour_min_blink(datetime.now())
                #push_min_sec(datetime.now())
                #push_sec_ms(datetime.now())
                update_hardware(ser)
                time.sleep(0.100)
                #time.sleep(1.000)

        except KeyboardInterrupt:
            print("\nStopping...")
            clear_pixels(ser)
            print("All LEDs turned off. Goodbye!")
        
        ser.close()

    except serial.SerialException as e:
        print(f"Error opening serial port: {e}")
        print("\nAdd yourself to the dialout group?")
        print(f"  sudo usermod -a -G dialout $USER")
        print("  (then log out and back in)")

if __name__ == "__main__":
    main()
