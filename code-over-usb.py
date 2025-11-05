# code.py - Upload this to the NeoPixel Trinkey as code.py
# This receives LED data over USB serial and displays it

import board
import neopixel
import sys

# Configuration
# 4 digits, 7 segments each, 8 LEDS per segement
# 2 "colon" LEDs
NUM_PIXELS = 4 * (7 * 8) + 2

pixels = neopixel.NeoPixel(board.DATA, NUM_PIXELS, auto_write=False)
pixels.fill((0, 0, 0))
pixels.show()

print("NeoPixel Trinkey ready - waiting for commands")
print(f"Configured for {NUM_PIXELS} LEDs")

# Main loop - block on readline for commands
while True:
    # This blocks until a line is received
    line = sys.stdin.readline().strip()
    
    if line:
        try:
            # Format: "pixel_index,r,g,b[,brightness]" or "SHOW" or "CLEAR"
            if line == "SHOW":
                pixels.show()
            elif line == "CLEAR":
                pixels.fill((0, 0, 0))
                pixels.show()
            else:
                parts = line.split(',')
                if len(parts) >= 4:
                    idx = int(parts[0])
                    r = int(parts[1])
                    g = int(parts[2])
                    b = int(parts[3])
                    
                    # Optional per-pixel brightness (0.0 to 1.0)
                    if len(parts) == 5:
                        brightness = float(parts[4])
                        r = int(r * brightness)
                        g = int(g * brightness)
                        b = int(b * brightness)
                    
                    if 0 <= idx < NUM_PIXELS:
                        pixels[idx] = (r, g, b)
        except (ValueError, IndexError) as e:
            print(f"Error: {e}")
