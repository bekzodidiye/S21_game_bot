# Gaming Club Telegram Bot

## 📋 Loyiha haqida
Gaming Club uchun turnir va event jarayonlarini to'liq avtomatlashtiruvchi professional Telegram bot.

## 🚀 Texnologiyalar
- **Bot Framework**: aiogram 3.x (Python)
- **Backend API**: FastAPI
- **Database**: PostgreSQL 15+
- **Cache**: Redis 7+
- **ORM**: SQLAlchemy 2.0 (async)
- **Migrations**: Alembic
- **Scheduler**: APScheduler
- **Image Generation**: Pillow
- **Deploy**: Docker + Docker Compose

## 📁 Loyiha tuzilmasi
```
gaming_club_bot/
├── bot/                    # Telegram bot qismi
│   ├── handlers/          # Xabarlarni qayta ishlash
│   ├── keyboards/         # Klaviaturalar
│   ├── middlewares/       # Auth, obuna tekshirish
│   ├── states/            # FSM holatlari
│   └── utils/             # Yordamchi funksiyalar
├── api/                   # FastAPI backend
│   ├── routers/           # API endpoints
│   ├── models/            # Database modellari
│   └── schemas/           # Pydantic sxemalar
├── core/                  # Umumiy konfiguratsiya
├── alembic/               # DB migratsiyalar
└── docker-compose.yml     # Deploy konfiguratsiyasi
```

## ⚙️ O'rnatish

### 1. Virtual environment yaratish
```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# yoki
venv\Scripts\activate     # Windows
```

### 2. Dependencies o'rnatish
```bash
pip install -r requirements.txt
```

### 3. Environment o'zgaruvchilar
`.env` fayl yaratish va sozlash:
```env
BOT_TOKEN=your_telegram_bot_token
ADMIN_IDS=123456789,987654321
DATABASE_URL=postgresql+asyncpg://user:password@localhost/gaming_club
REDIS_URL=redis://localhost:6379/0
```

### 4. Database migratsiyalari
```bash
alembic upgrade head
```

### 5. Botni ishga tushirish
```bash
python main.py
```

## 🐳 Docker bilan ishga tushirish
```bash
docker-compose up -d
```

## 📊 Asosiy funksiyalar
- ✅ Majburiy obuna tizimi
- ✅ Foydalanuvchi profili va statistika
- ✅ Event va turnir boshqaruvi
- ✅ Avtomatik bracket tuzish (Single/Double Elimination, Round Robin, Swiss)
- ✅ Screenshot anti-cheat tizimi
- ✅ ELO reyting tizimi
- ✅ Dispute (e'tiroz) boshqaruvi
- ✅ Ban va strike tizimi
- ✅ Avtomatik eslatmalar
- ✅ Admin panel
- ✅ Leaderboard va statistika

## 👥 Rollar
- **Oddiy o'yinchi**: Eventga qatnashish, natija yuborish
- **Moderator**: Natijalarni tekshirish, munozaralarni hal qilish
- **Admin**: To'liq boshqaruv

## 📱 Qo'llab-quvvatlanadigan o'yinlar
- PUBG Mobile
- Mobile Legends (MLBB)
- eFootball
- Free Fire
- Clash Royale
- Va boshqalar...

## 📈 Rivojlanish rejasi
- [x] Sprint 1 - MVP (asosiy funksiyalar)
- [ ] Sprint 2 - Anti-cheat va reyting
- [ ] Sprint 3 - Liga va kengaytmalar
- [ ] Sprint 4 - Monitoring va web-admin

## 📝 Litsenziya
MIT

## 👨‍💻 Muallif
Bekzod - Gaming Club Bot Developer
