#!/bin/bash

echo "🔧 Gaming Club Bot - Environment sozlash"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Ask for bot token
echo "📱 Telegram Bot Token ni kiriting:"
echo "   (@BotFather dan olingan token)"
read -p "Token: " BOT_TOKEN

# Ask for admin ID
echo ""
echo "👤 Admin Telegram ID ni kiriting:"
echo "   (@userinfobot dan ID ni oling)"
read -p "Admin ID: " ADMIN_ID

# Create .env file
cat > .env << EOF
# Telegram Bot
BOT_TOKEN=${BOT_TOKEN}
ADMIN_IDS=${ADMIN_ID}

# Database
DATABASE_URL=postgresql+asyncpg://gaming_user:gaming_pass@localhost:5432/gaming_club_db
DATABASE_ECHO=false

# Redis
REDIS_URL=redis://localhost:6379/0

# App Settings
DEBUG=true
LOG_LEVEL=INFO
TIMEZONE=Asia/Tashkent

# Webhook (optional, for production)
WEBHOOK_ENABLED=false
WEBHOOK_HOST=https://yourdomain.com
WEBHOOK_PATH=/webhook
WEBHOOK_SECRET=your_webhook_secret

# Rate Limiting
RATE_LIMIT_MESSAGES=20
RATE_LIMIT_PERIOD=60

# Tournament Settings
DEFAULT_ELO_START=1000
ELO_K_FACTOR=32
SCREENSHOT_REQUIRED=true
AUTO_REMINDER_ENABLED=true

# Channel Settings
ANNOUNCEMENT_CHANNEL_ID=0
EOF

echo ""
echo "✅ .env fayli yaratildi!"
echo ""
echo "📄 Yaratilgan sozlamalar:"
echo "   BOT_TOKEN: ${BOT_TOKEN:0:20}..."
echo "   ADMIN_IDS: ${ADMIN_ID}"
echo ""
echo "🚀 Endi botni ishga tushiring:"
echo "   ./run_bot.sh"
