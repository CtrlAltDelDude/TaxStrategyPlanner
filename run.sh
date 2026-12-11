#!/usr/bin/env bash

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APP="$SCRIPT_DIR/tax_planner.py"
PID_FILE="$SCRIPT_DIR/.tax_planner.pid"
LOG_FILE="$SCRIPT_DIR/.tax_planner.log"
PORT="${PORT:-8767}"

is_running() {
  if [[ ! -f "$PID_FILE" ]]; then
    return 1
  fi

  local pid
  pid="$(cat "$PID_FILE")"
  if [[ ! "$pid" =~ ^[0-9]+$ ]] || ! kill -0 "$pid" 2>/dev/null; then
    rm -f "$PID_FILE"
    return 1
  fi
  return 0
}

stop_server() {
  if ! is_running; then
    echo "Tax planner is not running."
    rm -f "$PID_FILE"
    return 0
  fi

  local pid
  pid="$(cat "$PID_FILE")"
  kill "$pid"

  for _ in {1..50}; do
    if ! kill -0 "$pid" 2>/dev/null; then
      rm -f "$PID_FILE"
      echo "Tax planner stopped."
      return 0
    fi
    sleep 0.1
  done

  kill -9 "$pid" 2>/dev/null || true
  rm -f "$PID_FILE"
  echo "Tax planner stopped (forced)."
}

start_server() {
  if is_running; then
    echo "Tax planner is already running (PID $(cat "$PID_FILE"))."
    return 0
  fi

  nohup python3 "$APP" >"$LOG_FILE" 2>&1 &
  local pid=$!
  echo "$pid" >"$PID_FILE"

  for _ in {1..30}; do
    if ! kill -0 "$pid" 2>/dev/null; then
      rm -f "$PID_FILE"
      echo "Tax planner failed to start. See $LOG_FILE"
      return 1
    fi
    if curl -fsS "http://127.0.0.1:$PORT/" >/dev/null 2>&1; then
      echo "Tax planner started (PID $pid) at http://127.0.0.1:$PORT"
      return 0
    fi
    sleep 0.1
  done

  echo "Tax planner did not become ready. See $LOG_FILE"
  return 1
}

status_server() {
  if is_running; then
    echo "Tax planner is running (PID $(cat "$PID_FILE")) at http://127.0.0.1:$PORT"
  else
    echo "Tax planner is not running."
  fi
}

case "${1:-start}" in
  start) start_server ;;
  stop) stop_server ;;
  restart)
    stop_server
    start_server
    ;;
  status) status_server ;;
  *)
    echo "Usage: $0 {start|stop|restart|status}"
    exit 2
    ;;
esac
