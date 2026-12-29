#!/bin/bash
# Watchdog: restart the monitor 10s after any exit.
cd "$(dirname "$0")"
while true; do
  python3 monitor.py >> monitor.log 2>&1
  echo "$(date '+%F %T') monitor exited, restart in 10s" >> monitor.log
  sleep 10
done
