#!/bin/bash

###############################################################################
# Todo App - Unified Startup Script
# 
# This script starts both Backend (FastAPI) and Frontend (Next.js) servers
# with a single command.
#
# Usage: ./start-app.sh
###############################################################################

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
BACKEND_PORT=8000
FRONTEND_PORT=3000
BACKEND_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/backend" && pwd)"
FRONTEND_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/frontend" && pwd)"

echo -e "${BLUE}╔════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║          Todo App - Starting Application               ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════╝${NC}"
echo ""

# Step 1: Kill any processes on ports 3000 and 8000
echo -e "${YELLOW}[1/4] Cleaning up existing processes...${NC}"
if command -v lsof &> /dev/null; then
    lsof -ti:$BACKEND_PORT | xargs kill -9 2>/dev/null || true
    lsof -ti:$FRONTEND_PORT | xargs kill -9 2>/dev/null || true
else
    pkill -f "uvicorn.*--port $BACKEND_PORT" 2>/dev/null || true
    pkill -f "next.*dev" 2>/dev/null || true
fi
sleep 2
echo -e "${GREEN}✓ Cleanup complete${NC}"
echo ""

# Step 2: Start Backend (FastAPI)
echo -e "${YELLOW}[2/4] Starting Backend Server (FastAPI + Uvicorn)...${NC}"
echo -e "   Port: http://localhost:$BACKEND_PORT"
echo -e "   API Docs: http://localhost:$BACKEND_PORT/docs"
cd "$BACKEND_DIR"

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo -e "${RED}✗ Virtual environment not found. Please run: uv sync${NC}"
    exit 1
fi

# Activate virtual environment and start backend
source .venv/bin/activate
nohup uvicorn main:app --port $BACKEND_PORT --host 0.0.0.0 > /tmp/backend.log 2>&1 &
BACKEND_PID=$!
echo -e "   PID: $BACKEND_PID"
sleep 5

# Verify backend started
if curl -s http://localhost:$BACKEND_PORT/health > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Backend started successfully${NC}"
else
    echo -e "${RED}✗ Backend failed to start. Check /tmp/backend.log for details${NC}"
    exit 1
fi
echo ""

# Step 3: Start Frontend (Next.js)
echo -e "${YELLOW}[3/4] Starting Frontend Server (Next.js 16)...${NC}"
echo -e "   Port: http://localhost:$FRONTEND_PORT"
cd "$FRONTEND_DIR"

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo -e "${RED}✗ Dependencies not installed. Please run: npm install${NC}"
    exit 1
fi

# Start frontend
nohup npm run dev > /tmp/frontend.log 2>&1 &
FRONTEND_PID=$!
echo -e "   PID: $FRONTEND_PID"
sleep 8

# Verify frontend started
if curl -s http://localhost:$FRONTEND_PORT > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Frontend started successfully${NC}"
else
    echo -e "${RED}✗ Frontend failed to start. Check /tmp/frontend.log for details${NC}"
    exit 1
fi
echo ""

# Step 4: Summary
echo -e "${GREEN}╔════════════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║              Application Started Successfully!         ║${NC}"
echo -e "${GREEN}╚════════════════════════════════════════════════════════╝${NC}"
echo ""
echo -e "${BLUE}📍 Access Points:${NC}"
echo -e "   Frontend:  ${GREEN}http://localhost:$FRONTEND_PORT${NC}"
echo -e "   Backend:   ${GREEN}http://localhost:$BACKEND_PORT${NC}"
echo -e "   API Docs:  ${GREEN}http://localhost:$BACKEND_PORT/docs${NC}"
echo ""
echo -e "${YELLOW}📋 Process IDs:${NC}"
echo -e "   Backend:   $BACKEND_PID"
echo -e "   Frontend:  $FRONTEND_PID"
echo ""
echo -e "${YELLOW}🛑 To Stop:${NC}"
echo -e "   kill $BACKEND_PID $FRONTEND_PID"
echo -e "   Or run: ./stop-app.sh"
echo ""
echo -e "${YELLOW}📝 Logs:${NC}"
echo -e "   Backend:   /tmp/backend.log"
echo -e "   Frontend:  /tmp/frontend.log"
echo ""

# Keep script running to show logs (optional)
echo -e "${YELLOW}Press Ctrl+C to stop viewing logs (servers will keep running)${NC}"
tail -f /tmp/backend.log /tmp/frontend.log 2>/dev/null || true
