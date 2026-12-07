#!/bin/sh
# Run as root (pkexec ./install.sh or sudo ./install.sh). Installs python-evdev and the filter service.
set -e
cd "$(dirname "$0")"
if /usr/bin/python3 -c 'import evdev' 2>/dev/null; then
  : # already installed
elif command -v pacman >/dev/null; then
  pacman -S --needed --noconfirm python-evdev
elif command -v apt-get >/dev/null; then
  apt-get install -y python3-evdev
elif command -v dnf >/dev/null; then
  dnf install -y python3-evdev
elif command -v zypper >/dev/null; then
  zypper --non-interactive install python3-evdev
else
  echo "install python-evdev for /usr/bin/python3 with your package manager, then run this again" >&2
  exit 1
fi
modprobe uinput 2>/dev/null || true
install -Dm644 wheelfilter.py /usr/local/lib/razer-wheel-filter/wheelfilter.py
install -Dm644 razer-wheel-filter.py /usr/local/lib/razer-wheel-filter/razer-wheel-filter.py
install -Dm644 razer-wheel-filter.service /etc/systemd/system/razer-wheel-filter.service
systemctl daemon-reload
systemctl enable --now razer-wheel-filter.service
systemctl restart razer-wheel-filter.service
