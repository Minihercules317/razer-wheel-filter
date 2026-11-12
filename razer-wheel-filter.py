"""Grab the BlackWidow Elite's media interface and re-emit it with the volume wheel debounced.

Everything except the wheel's VOLUMEUP/VOLUMEDOWN steps is forwarded untouched
through a uinput clone of the device. Waits for the keyboard to appear and
survives unplugging.
"""
import os
import sys
import time

from evdev import InputDevice, UInput, ecodes

from wheelfilter import WheelFilter

DEVICE = "/dev/input/by-id/usb-Razer_Razer_BlackWidow_Elite-if01-event-kbd"
WHEEL = {ecodes.KEY_VOLUMEUP: 1, ecodes.KEY_VOLUMEDOWN: -1}
KEY_FOR = {d: code for code, d in WHEEL.items()}
VERBOSE = "-v" in sys.argv


def run(dev):
    wheel = WheelFilter()
    with UInput.from_device(dev, name=f"{dev.name} (wheel filtered)") as ui:
        dev.grab()
        for ev in dev.read_loop():
            if ev.type == ecodes.EV_KEY and ev.code in WHEEL:
                if ev.value != 1:
                    continue
                out = wheel.step(WHEEL[ev.code], ev.timestamp())
                if VERBOSE:
                    print(f"{ev.timestamp():.3f} raw {WHEEL[ev.code]:+d} -> {out}", flush=True)
                for d in out:
                    ui.write(ecodes.EV_KEY, KEY_FOR[d], 1)
                    ui.syn()
                    ui.write(ecodes.EV_KEY, KEY_FOR[d], 0)
                    ui.syn()
            elif ev.type == ecodes.EV_MSC:
                continue
            else:
                ui.write_event(ev)


def main():
    while True:
        if not os.path.exists(DEVICE):
            time.sleep(2)
            continue
        try:
            dev = InputDevice(DEVICE)
            print(f"filtering {dev.path} ({dev.name})", flush=True)
            run(dev)
        except OSError as e:
            print(f"device lost: {e}", flush=True)
            time.sleep(1)


if __name__ == "__main__":
    main()
