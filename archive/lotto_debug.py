#!/usr/bin/env python3
import sys

print("Lottery Analysis & Simulation Tool (DEBUG version)")
print("DEBUG: Banner printed – script has started")

try:
    print("DEBUG: About to ask for white_pool")
    white_pool_str = input("White pool (1-99): ")
    print(f"DEBUG: raw input received: '{white_pool_str}'")
    white_pool = int(white_pool_str)
    print("DEBUG: white_pool converted successfully")
except Exception as e:
    print(f"ERROR during white_pool input: {type(e).__name__}: {e}")
    sys.exit(1)

try:
    print("DEBUG: About to ask for red_pool")
    red_pool = int(input("Red pool (1-50): "))
    print("DEBUG: red_pool received and converted")
except Exception as e:
    print(f"ERROR during red_pool input: {type(e).__name__}: {e}")
    sys.exit(1)

try:
    print("DEBUG: About to ask for draw_white")
    draw_white = int(input(f"White draw count (≤{white_pool}): "))
    print("DEBUG: draw_white received and converted")
except Exception as e:
    print(f"ERROR during draw_white input: {type(e).__name__}: {e}")
    sys.exit(1)

try:
    print("DEBUG: About to ask for draw_red")
    draw_red = int(input(f"Red draw count (≤{red_pool}): "))
    print("DEBUG: draw_red received and converted")
except Exception as e:
    print(f"ERROR during draw_red input: {type(e).__name__}: {e}")
    sys.exit(1)

print("\nDEBUG: All inputs collected successfully!")
print("If you see this line, the input section is working.")
print("The full script should now continue normally.")
