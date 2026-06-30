#!/bin/bash

echo "🎮 Gaming Club Bot - Starting..."
echo "=================================="

cd /home/Bekzod/Desktop/game_bot

# Kill any existing bot instances
pkill -9 -f "python.*run_simple.py" 2>/dev/null
pkill -9 -f "python.*main.py" 2>/dev/null

sleep 2

# Start bot in background
nohup python3 run_simple.py > bot_output.log 2>&1 &

BOT_PID=$!

echo "✅ Bot started with PID: $BOT_PID"
echo ""
echo "📊 Check logs:"
echo "   tail -f bot_output.log"
echo ""
echo "🛑 Stop bot:"
echo "   kill $BOT_PID"
echo ""
echo "=================================="
