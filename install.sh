#!/bin/sh
# Run as root (pkexec ./install.sh). Installs python-evdev and the filter service.
set -e
cd "$(dirname "$0")"
pacman -S --needed --noconfirm python-evdev
install -Dm644 wheelfilter.py /usr/local/lib/razer-wheel-filter/wheelfilter.py
install -Dm644 razer-wheel-filter.py /usr/local/lib/razer-wheel-filter/razer-wheel-filter.py
install -Dm644 razer-wheel-filter.service /etc/systemd/system/razer-wheel-filter.service
systemctl daemon-reload
systemctl enable --now razer-wheel-filter.service
systemctl restart razer-wheel-filter.service
