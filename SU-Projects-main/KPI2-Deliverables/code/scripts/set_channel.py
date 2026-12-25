#!/usr/bin/env python3
"""Change the radio channel by hand, for live tests (the testbed must be running).
  set_channel.py stable        middle quality, does not move (path loss 8 dB)
  set_channel.py slow          good <-> bad every 10 s, until Ctrl+C
  set_channel.py fast          good <-> bad every 0.4 s, until Ctrl+C
  set_channel.py 12            any path loss from 0 (best) to 18 dB (very bad)
"""
import math, sys, time
from channel import Channel

PERIOD = {"slow": 10, "fast": 0.4}
arg = sys.argv[1] if len(sys.argv) == 2 else ""
try:
    loss = 8.0 if arg == "stable" or arg in PERIOD else float(arg)
except ValueError:
    sys.exit(__doc__)
if not 0 <= loss <= 18:
    sys.exit("Use a value from 0 to 18: at 20 dB the phone loses the network and does not come back.")
try:
    ch = Channel()
except OSError:
    sys.exit("The phone (UE) is not running: start the testbed first (code/scripts/testbed.sh start).")
ch.set_ploss(loss)
if arg in PERIOD:
    print(f"{arg} fading: the path loss moves between 3 and 13 dB every {PERIOD[arg]} s. Press Ctrl+C to stop.", flush=True)
    t0 = time.time()
    try:
        while True:
            ch.set_ploss(8 + 5 * math.sin(2 * math.pi * (time.time() - t0) / PERIOD[arg]))
            time.sleep(0.02)
    except KeyboardInterrupt:
        ch.set_ploss(8)
        print()
time.sleep(0.2)
ch.close()
print(f"The path loss is now {loss:g} dB and does not move.")
