# razer-wheel-filter

Software debounce for a worn keyboard volume wheel on Linux. Built for the Razer BlackWidow Elite (1532:0228),
and works with any keyboard whose wheel sends volume up/down keys (see "Other keyboards").
Written by Claude (Claude Code), 2026-11-07.

## Diagnosis
The wheel sends correct HID consumer codes (`02 e9` volume up, `02 ea` volume down),
so nothing was mis-mapped. The encoder bounces: in one-direction-only captures,
38% (clockwise) and 44% (counter-clockwise) of steps were reported backwards.
Steps arriving <40 ms after the previous step were ~50/50; steps 40–320 ms apart
were ~80–95% correct. Cleaning with isopropyl alcohol helped only slightly.

## How it works
`razer-wheel-filter.py` grabs the keyboard's media interface (by default
`/dev/input/by-id/usb-Razer_Razer_BlackWidow_Elite-if01-event-kbd`; normal typing is on a different interface)
and re-emits it through a uinput clone. `wheelfilter.py` drops steps within 40 ms of the previous
raw step, then only accepts a direction reversal after a 1 s pause or 3 reversed
steps in a row. Tuned on labelled captures from one worn wheel: 0 wrong steps, ~half the raw step count.
Fast spins lose steps by design, so it's only worth running on a wheel that misbehaves.

## Use
Needs Linux with systemd and `python-evdev` for `/usr/bin/python3`. The installer installs it with pacman, apt,
dnf or zypper; on anything else install it yourself first.

- Install: `sudo ./install.sh` (or `pkexec ./install.sh`): installs python-evdev, enables `razer-wheel-filter.service`
- Remove: `sudo ./uninstall.sh`
- Check: `journalctl -u razer-wheel-filter` should say `filtering /dev/input/... (Razer Razer BlackWidow Elite)`

## Other keyboards
Find the interface that sends the volume keys:

    ls /dev/input/by-id/        # usually the ...-if01-event-kbd or ...-event-if01 entry for media keys
    sudo evtest /dev/input/by-id/<entry>   # turn the wheel: you should see KEY_VOLUMEUP / KEY_VOLUMEDOWN

Then point the service at it:

    sudo systemctl edit razer-wheel-filter
    # add:
    [Service]
    Environment=RWF_DEVICE=/dev/input/by-id/<entry>

and `sudo systemctl restart razer-wheel-filter`. The filter refuses a device without volume keys
(the service then stops instead of restarting).

## Retune for your wheel
The timings come from one worn encoder; yours may bounce differently.

    sudo systemctl stop razer-wheel-filter
    sudo python3 /usr/local/lib/razer-wheel-filter/razer-wheel-filter.py -v | tee capture.log
    # turn the wheel one direction only, in slow and fast bursts with pauses between them; Ctrl+C when done
    python3 replay.py capture.log                  # raw vs filtered per burst, default 0.04 1.0 3
    python3 replay.py capture.log 0.06 1.0 4       # try other min_gap settle confirm values
    sudo systemctl start razer-wheel-filter

Pick values that leave no wrong-direction letters in the one-direction bursts, then set them as the
`WheelFilter(...)` defaults in `wheelfilter.py` and run the installer again.

## Licence

MIT, see `LICENSE`.
