#!/usr/bin/env bash
set -e

echo "1. Starting Postgres and FastAPI backend..."
docker compose up -d --build

echo "2. Waiting for backend API to be ready..."
until curl -sf http://localhost:8000/repos >/dev/null 2>&1; do
  sleep 1
done
echo "   Backend is up on http://localhost:8000"

echo "3. Running local sync agent..."
python3 agent/sync_agent.py

echo "4. Starting Next.js frontend..."
cd frontend
if [ ! -d "node_modules" ]; then
  echo "   Installing frontend dependencies..."
  npm install
fi

# Start Next.js in the background and clean it up on Ctrl+C
npm run dev &
FRONTEND_PID=$!

trap "echo ''; echo 'Stopping frontend...'; kill $FRONTEND_PID 2>/dev/null; exit 0" INT TERM

echo ""
echo "RepoPulse is running!"
echo "  Dashboard: http://localhost:3000"
echo "  API Docs:  http://localhost:8000/docs"
echo "  Press Ctrl+C to stop the frontend (backend stays running in Docker)."
echo ""

wait $FRONTEND_PID