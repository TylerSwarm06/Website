#!/bin/bash

WATCH_DIR="/home/sd/portfolio/frontend"
DEPLOY_SCRIPT="/home/sd/portfolio/deploy.sh"

while inotifywait -r -e modify,create,delete --exclude '(^|/)dist(/|$)|\.swp$|\.tmp$|~$' "$WATCH_DIR"; do
  echo "[$(date)] Changes detected → deploying..."
  "$DEPLOY_SCRIPT"
done
