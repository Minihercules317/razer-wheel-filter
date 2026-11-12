# razer-wheel-filter

Software debounce for the worn volume wheel on a Razer BlackWidow Elite (1532:0228).
Written by Claude (Claude Code), 2026-11-07.

## Diagnosis
The wheel sends correct HID consumer codes (`02 e9` volume up, `02 ea` volume down),
so nothing was mis-mapped. The encoder bounces: in one-direction-only captures,
38% (clockwise) and 44% (counter-clockwise) of steps were reported backwards.
Steps arriving <40 ms after the previous step were ~50/50; steps 40–320 ms apart
were ~80–95% correct. Cleaning with isopropyl alcohol helped only slightly.

## How it works
`razer-wheel-filter.py` grabs `/dev/input/by-id/usb-Razer_Razer_BlackWidow_Elite-if01-event-kbd`
(volume/media keys only; normal typing is on a different interface) and re-emits it
through a uinput clone. `wheelfilter.py` drops steps within 40 ms of the previous
raw step, then only accepts a direction reversal after a 1 s pause or 3 reversed
steps in a row. Tuned on labelled captures: 0 wrong steps, ~half the raw step count.

## Use
- Install: `pkexec ./install.sh` (installs python-evdev, enables `razer-wheel-filter.service`)
- Remove: `pkexec ./uninstall.sh`
- Debug: `pkexec systemctl stop razer-wheel-filter`, then
  `pkexec python3 /usr/local/lib/razer-wheel-filter/razer-wheel-filter.py -v`
- Retune: `python3 replay.py <capture.log> [min_gap settle confirm]`
