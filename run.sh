#!/usr/bin/env bash
set -e

if [ -f .env ]; then
  set -a
  source .env
  set +a
fi

echo "Starting RepoPulse backend & Postgres..."
docker compose up -d --build

echo "Waiting for API to be ready..."
until curl -sf http://localhost:8000/ > /dev/null; do
  sleep 1
done

echo "Running local sync agent..."
python3 agent/sync_agent.py

echo "Done! Check http://localhost:8000/repos"