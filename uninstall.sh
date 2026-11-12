#!/bin/sh
# Run as root (pkexec ./uninstall.sh). Removes the service; leaves python-evdev installed.
systemctl disable --now razer-wheel-filter.service
rm -f /etc/systemd/system/razer-wheel-filter.service
rm -rf /usr/local/lib/razer-wheel-filter
systemctl daemon-reload
