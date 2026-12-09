#!/usr/bin/env bash
# Stops this Vast instance when overnight.sh has not been running for 10 minutes (finished or crashed),
# or after MAX_HOURS in total, whichever comes first. Needs: pip install vastai; vastai set api-key <key>.
#   setsid nohup bash scripts/guard.sh > guard.log 2>&1 < /dev/null &
# WATCH = the process to watch (default scripts/overnight.sh).
TOPIC="${NTFY:-}"; MAX_HOURS="${MAX_HOURS:-14}"; ID="${CONTAINER_ID:-${VAST_CONTAINERLABEL#C.}}"; WATCH="${WATCH:-scripts/overnight.sh}"
start=$(date +%s); idle=0
echo "guard: instance $ID, max $MAX_HOURS h"
while true; do
  if pgrep -f "$WATCH" >/dev/null; then idle=0; else idle=$((idle + 1)); fi
  hours=$(( ($(date +%s) - start) / 3600 ))
  if [ "$idle" -ge 10 ] || [ "$hours" -ge "$MAX_HOURS" ]; then
    [ -n "$TOPIC" ] && curl -s -d "Guard: stopping instance $ID (jobs ended, or $MAX_HOURS h limit). Destroy it after checking results." "ntfy.sh/$TOPIC" >/dev/null
    sleep 120
    vastai stop instance "$ID"
    exit
  fi
  sleep 60
done
