#!/bin/bash
# Runs the full Rattle compiler bootstrap overnight without starving other
# services on the machine.
#
#  1. Checks free memory first and stops if there is too little.
#  2. Runs the build in its own systemd unit with a hard memory cap, so that if
#     it needs more than the machine can spare, the build is stopped and
#     everything else keeps running.
#  3. Records wall-clock time, peak memory and the result.
#
# Usage: overnight-build.sh [path-to-rattle-repo]
# BUILD_CMD can override the build command (used to test this script).
set -uo pipefail
export XDG_RUNTIME_DIR=${XDG_RUNTIME_DIR:-/run/user/$(id -u)}
export DBUS_SESSION_BUS_ADDRESS=${DBUS_SESSION_BUS_ADDRESS:-unix:path=$XDG_RUNTIME_DIR/bus}

RATTLE=${1:-$HOME/projects/rattle}
BUILD_CMD=${BUILD_CMD:-./bootstrap.sh}
MIN_FREE_GIB=${MIN_FREE_GIB:-29}   # do not start below this
HEADROOM_GIB=3                     # always left for everything else
UNIT=${UNIT:-rattle-bootstrap}
LOG=${LOG:-$HOME/projects/rattle-bootstrap-$(date +%F).log}

# Optional machine-specific settings (not committed), e.g. EXTRA_PATH for cargo.
[ -f "$(dirname "$0")/local.env" ] && source "$(dirname "$0")/local.env"
BUILD_PATH="${EXTRA_PATH:+$EXTRA_PATH:}$HOME/.cargo/bin:$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin"

say() { echo "[$(date '+%F %T')] $*" | tee -a "$LOG"; }

avail=$(awk '/MemAvailable/ {print int($2/1048576)}' /proc/meminfo)
say "Free memory: ${avail} GiB (minimum to start: ${MIN_FREE_GIB} GiB)"
if [ "$avail" -lt "$MIN_FREE_GIB" ]; then
  say "RESULT: not started, too little free memory."
  exit 3
fi
cap=$((avail - HEADROOM_GIB))
say "Starting build with a ${cap} GiB memory cap: $BUILD_CMD"

systemctl --user reset-failed "$UNIT.service" 2>/dev/null
start=$(date +%s)
systemd-run --user --unit="$UNIT" --wait --pipe --quiet \
  -p MemoryMax="${cap}G" -p MemorySwapMax=6G -p CPUWeight=20 -p Nice=10 \
  -p OOMScoreAdjust=600 -p RemainAfterExit=no \
  --setenv=PATH="$BUILD_PATH" --setenv=HOME="$HOME" \
  --working-directory="$RATTLE/rattle" \
  /bin/bash -c "$BUILD_CMD" >>"$LOG" 2>&1
code=$?
mins=$(( ($(date +%s) - start) / 60 ))
say "Build exit code: $code after ${mins} minutes"
journalctl --user -u "$UNIT.service" --since "@$start" --no-pager -o cat 2>/dev/null \
  | grep -E "Consumed|memory peak|OOM|oom-kill|Failed with result" | tee -a "$LOG"
if [ "$code" -eq 0 ] && [ -x "$RATTLE/rattle/build/rattle" ]; then
  say "RESULT: success, compiler is at $RATTLE/rattle/build/rattle"
else
  say "RESULT: build did not finish (exit $code). See the lines above."
fi
exit $code
