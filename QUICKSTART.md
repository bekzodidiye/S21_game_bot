# Gaming Club Bot - Tez ishga tushirish

## ⚡ 5 daqiqada ishga tushiring!

### 1️⃣ Bot Token olish
1. Telegram da [@BotFather](https://t.me/BotFather) ni oching
2. `/newbot` buyrug'ini yuboring
3. Bot nomi va username ni kiriting
4. Token ni saqlang (masalan: `1234567890:ABCdefGHIjklMNOpqrsTUVwxyz`)

### 2️⃣ .env faylni sozlash
```bash
cd /home/Bekzod/Desktop/game_bot
nano .env
```

Quyidagilarni o'zgartiring:
```env
# .env faylida:
BOT_TOKEN=SENING_TOKEN_SHUNGA_OLIB_QO'Y
ADMIN_IDS=SENING_TELEGRAM_ID_SHUNGA_QO'Y

# Database (Docker ishlatmasangiz)
DATABASE_URL=postgresql+asyncpg://gaming_user:gaming_pass@localhost:5432/gaming_club_db
```

### 3️⃣ Telegram ID ni olish
1. [@userinfobot](https://t.me/userinfobot) ga `/start` yuboring
2. ID ni ko'ring (masalan: 123456789)
3. .env da `ADMIN_IDS=123456789` qiling

### 4️⃣ Docker bilan ishga tushirish (OSON!)
```bash
cd /home/Bekzod/Desktop/game_bot

# Barcha xizmatlarni ishga tushirish
docker-compose up -d

# Loglarni ko'rish
docker-compose logs -f bot

# To'xtatish
docker-compose down
```

### 5️⃣ Lokal ishga tushirish (Docker siz)

#### A. PostgreSQL o'rnatish
```bash
sudo pacman -S postgresql  # Arch Linux

# PostgreSQL ni ishga tushirish
sudo systemctl start postgresql
sudo systemctl enable postgresql

# Database yaratish
sudo -u postgres psql
CREATE DATABASE gaming_club_db;
CREATE USER gaming_user WITH PASSWORD 'gaming_pass';
GRANT ALL PRIVILEGES ON DATABASE gaming_club_db TO gaming_user;
\q
```

#### B. Redis o'rnatish
```bash
sudo pacman -S redis

# Redis ni ishga tushirish
sudo systemctl start redis
sudo systemctl enable redis
```

#### C. Python dependencies
```bash
cd /home/Bekzod/Desktop/game_bot
source venv/bin/activate
pip install -r requirements.txt
```

#### D. Database migratsiya
```bash
alembic upgrade head
```

#### E. Botni ishga tushirish
```bash
python main.py
```

---

## ✅ Tekshirish

Bot ishga tushgandan keyin:

1. Telegram da botingizga `/start` yuboring
2. `🎮 Gaming Club Bot ga xush kelibsiz!` xabarini ko'rasiz
3. `/help` va `/status` buyruqlarini sinab ko'ring

---

## 🐛 Muammolar?

### Bot ishlamayapti
```bash
# Loglarni tekshiring
tail -f logs/bot_*.log

# Yoki Docker da
docker-compose logs bot
```

### BOT_TOKEN xato
```
Error: "Unauthorized" yoki "Invalid token"
```
**Yechim**: .env da BOT_TOKEN ni to'g'ri kiriting

### Database xato
```
Error: "Could not connect to database"
```
**Yechim**: PostgreSQL ishga tushirilganini tekshiring:
```bash
sudo systemctl status postgresql
```

### Redis xato
```
Error: "Could not connect to Redis"
```
**Yechim**: Redis ishga tushirilganini tekshiring:
```bash
sudo systemctl status redis
```

---

## 🎯 Keyingi qadamlar

Bot ishlaganidan keyin:
1. Admin panelni qo'shish
2. Turnir yaratish funksiyasini yoqish
3. Majburiy obuna tizimini sozlash
4. Bracket generatsiya testlash

Hozircha faqat basic commands ishlayapti:
- `/start` - Botni ishga tushirish
- `/help` - Yordam
- `/status` - Status

To'liq funksiyalar TODO.md da ko'rsatilgan! 🚀

---

**Eng muhim:** BOT_TOKEN va ADMIN_IDS ni to'ldiring! ⚠️
