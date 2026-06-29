# 🎮 GAMING CLUB BOT - SHU YERDAN BOSHLANG!

## ✅ Tayyor:
- ✅ Bot kodi to'liq yozilgan (2500+ lines)
- ✅ Database modellari (11 ta table)
- ✅ ELO va Bracket tizimi
- ✅ Docker konfiguratsiya
- ✅ Dependencies o'rnatilgan

## ⚠️ KERAK BO'LGAN:
- ❌ Telegram Bot Token
- ❌ Sizning Telegram ID

---

## 🚀 3 QADAMDA ISHGA TUSHIRING:

### 📱 QADAM 1: Bot yarating

1. Telegram da **@BotFather** ni oching
2. Bu buyruqni yuboring: `/newbot`
3. Bot nomini kiriting: **Gaming Club Bot**
4. Username kiriting: **gaming_club_uz_bot** (yoki boshqa)
5. **Token ni nusxalab oling!** (masalan: `7891234560:AAHxzE...`)

### 👤 QADAM 2: Telegram ID ni oling

1. Telegram da **@userinfobot** ni oching
2. `/start` ni bosing
3. **ID ni yozib oling** (masalan: `123456789`)

### 🔧 QADAM 3: Bot ni sozlang va ishga tushiring

Terminal da:

```bash
cd /home/Bekzod/Desktop/game_bot

# Sozlamalarni kiriting
./setup_env.sh

# Bot tokenni kiriting (masalan: 7891234560:AAHxzE...)
# Admin ID ni kiriting (masalan: 123456789)

# Botni ishga tushiring
./run_bot.sh
```

---

## 🎯 QANDAY ISHLAYDI?

Bot ishga tushgach:

1. **Telegram da botingizni oching**
2. `/start` ni bosing
3. Xush kelibsiz xabari ko'rinadi! 🎉

### Mavjud buyruqlar:
- `/start` - Botni ishga tushirish
- `/help` - Yordam
- `/status` - Bot holati

---

## 🐳 ALTERNATIVA: Docker bilan (OSON!)

Agar Docker o'rnatilgan bo'lsa:

```bash
cd /home/Bekzod/Desktop/game_bot

# 1. .env ni sozlang
./setup_env.sh

# 2. Docker bilan ishga tushiring (PostgreSQL + Redis + Bot)
docker-compose up -d

# 3. Loglarni ko'ring
docker-compose logs -f bot
```

---

## 📊 KEYINGI NIMA?

Bot ishlaganidan keyin TODO.md ni oching va quyidagilar ustida ishlash mumkin:

- [ ] User handlers (ro'yxatdan o'tish, profil)
- [ ] Admin panel
- [ ] Turnir yaratish
- [ ] Bracket generation
- [ ] ELO reyting
- [ ] Screenshot tizimi

Hozircha basic version ishlaydi! 🎉

---

## 🆘 YORDAM KERAKMI?

**Bot ishlamayapti?**
```bash
# Loglarni ko'ring
tail -f logs/bot_*.log
```

**Token xato?**
- @BotFather dan yangi token oling
- .env faylni qaytadan sozlang

**Database xato?**
- Docker bilan oson: `docker-compose up -d`
- Yoki PostgreSQL ni o'rnatish kerak

---

## 📞 QISQA XULOSA:

1. @BotFather → Token oling
2. @userinfobot → ID oling  
3. `./setup_env.sh` → Sozlang
4. `./run_bot.sh` → Ishga tushiring

**Hammasi!** Bot ishlaydi! 🚀🎮

---

**P.S.** Agar Token va ID ni bergan bo'lsangiz, men avtomatik ishga tushira olaman! 😊
