"""Grab a keyboard's media interface and re-emit it with the volume wheel debounced.

Everything except the wheel's VOLUMEUP/VOLUMEDOWN steps is forwarded untouched
through a uinput clone of the device. Waits for the keyboard to appear and
survives unplugging.

    razer-wheel-filter.py [-v] [--device PATH]

The device defaults to the Razer BlackWidow Elite's media interface. For another
keyboard, pass --device or set RWF_DEVICE (see the README for finding the path).
-v prints every raw step; that output is also a capture that replay.py can read.
"""
import os
import sys
import time

from evdev import InputDevice, UInput, ecodes

from wheelfilter import WheelFilter

DEFAULT_DEVICE = "/dev/input/by-id/usb-Razer_Razer_BlackWidow_Elite-if01-event-kbd"
WHEEL = {ecodes.KEY_VOLUMEUP: 1, ecodes.KEY_VOLUMEDOWN: -1}
KEY_FOR = {d: code for code, d in WHEEL.items()}
VERBOSE = "-v" in sys.argv


def device_path():
    if "--device" in sys.argv:
        i = sys.argv.index("--device")
        if i + 1 >= len(sys.argv):
            raise SystemExit("--device needs a path, e.g. /dev/input/by-id/usb-...-event-kbd")
        return sys.argv[i + 1]
    return os.environ.get("RWF_DEVICE") or DEFAULT_DEVICE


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
    path = device_path()
    print(f"waiting for {path}", flush=True)
    while True:
        if not os.path.exists(path):
            time.sleep(2)
            continue
        try:
            dev = InputDevice(path)
            keys = dev.capabilities().get(ecodes.EV_KEY, [])
            if not any(code in keys for code in WHEEL):
                print(f"{path} ({dev.name}) has no volume keys; pick the keyboard's media interface", file=sys.stderr)
                sys.exit(3)  # wrong device: the service doesn't restart on this code
            print(f"filtering {dev.path} ({dev.name})", flush=True)
            run(dev)
        except OSError as e:
            print(f"device lost: {e}", flush=True)
            time.sleep(1)


if __name__ == "__main__":
    main()
