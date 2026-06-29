#!/bin/bash

# Gaming Club Bot ishga tushirish script

echo "🎮 Gaming Club Bot ni ishga tushirish..."
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "❌ .env fayli topilmadi!"
    echo "📝 .env.example dan nusxa oling:"
    echo "   cp .env.example .env"
    echo "   nano .env  # va BOT_TOKEN ni to'ldiring"
    exit 1
fi

# Check if BOT_TOKEN is set
if grep -q "your_bot_token_from_@BotFather" .env; then
    echo "⚠️  BOT_TOKEN hali to'ldirilmagan!"
    echo ""
    echo "📱 Bot yaratish:"
    echo "   1. Telegram da @BotFather ga boring"
    echo "   2. /newbot buyrug'ini yuboring"
    echo "   3. Token ni .env faylga qo'ying"
    echo ""
    echo "✏️  .env faylni tahrirlash:"
    echo "   nano .env"
    exit 1
fi

# Activate virtual environment
if [ ! -d "venv" ]; then
    echo "📦 Virtual environment yaratilayapti..."
    python3 -m venv venv
fi

echo "🔧 Virtual environment faollashtirilmoqda..."
source venv/bin/activate

# Install dependencies if needed
if [ ! -f "venv/bin/alembic" ]; then
    echo "📚 Dependencies o'rnatilmoqda..."
    pip install -q --upgrade pip
    pip install -q -r requirements.txt
fi

# Check if Docker is running (for database)
if ! docker-compose ps | grep -q "postgres.*Up"; then
    echo "🐳 Docker servislari ishga tushirilmoqda..."
    docker-compose up -d postgres redis
    echo "⏳ Database tayyor bo'lguncha kutilmoqda..."
    sleep 5
fi

# Run migrations
echo "🗄️  Database migratsiyalari..."
alembic upgrade head 2>/dev/null || echo "⚠️  Migration xato (birinchi marta bo'lishi mumkin)"

echo ""
echo "✅ Bot tayyor! Ishga tushirilmoqda..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Run the bot
python main.py
