#!/bin/bash

###############################################################################
# Todo App - Stop Script
# 
# Stops both Backend and Frontend servers
#
# Usage: ./stop-app.sh
###############################################################################

echo "🛑 Stopping Todo App servers..."

# Kill processes on ports
if command -v lsof &> /dev/null; then
    lsof -ti:8000 | xargs kill -9 2>/dev/null && echo "✓ Backend stopped" || echo "✗ Backend not running"
    lsof -ti:3000 | xargs kill -9 2>/dev/null && echo "✓ Frontend stopped" || echo "✗ Frontend not running"
else
    pkill -f "uvicorn.*--port 8000" 2>/dev/null && echo "✓ Backend stopped" || echo "✗ Backend not running"
    pkill -f "next.*dev" 2>/dev/null && echo "✓ Frontend stopped" || echo "✗ Frontend not running"
fi

echo ""
echo "✅ All servers stopped"
