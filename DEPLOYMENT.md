# Gaming Club Bot - Deploy qo'llanma

## 🚀 Tez boshlanish

### 1. Talablar
- Python 3.11+
- PostgreSQL 15+
- Redis 7+
- Docker va Docker Compose (ixtiyoriy)

### 2. O'rnatish (Local)

#### 2.1 Repositoryni klonlash
```bash
cd /home/Bekzod/Desktop/game_bot
```

#### 2.2 Virtual environment yaratish
```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
```

#### 2.3 Dependencies o'rnatish
```bash
pip install -r requirements.txt
```

#### 2.4 Environment sozlash
```bash
cp .env.example .env
nano .env  # yoki boshqa text editor
```

Kerakli o'zgaruvchilarni to'ldiring:
- `BOT_TOKEN` - @BotFather dan olingan token
- `ADMIN_IDS` - Admin Telegram ID lari (vergul bilan ajratilgan)
- `DATABASE_URL` - PostgreSQL connection string
- `REDIS_URL` - Redis connection string

#### 2.5 Database yaratish
```bash
# PostgreSQL ga kiring
sudo -u postgres psql

# Database va user yaratish
CREATE DATABASE gaming_club_db;
CREATE USER gaming_user WITH PASSWORD 'gaming_pass';
GRANT ALL PRIVILEGES ON DATABASE gaming_club_db TO gaming_user;
\q
```

#### 2.6 Migratsiyalar
```bash
alembic upgrade head
```

#### 2.7 Botni ishga tushirish
```bash
python main.py
```

---

## 🐳 Docker bilan deploy

### 1. Docker Compose bilan ishga tushirish
```bash
# .env faylni sozlash
cp .env.example .env
nano .env

# Barcha servislarni ishga tushirish
docker-compose up -d

# Loglarni ko'rish
docker-compose logs -f bot

# To'xtatish
docker-compose down
```

### 2. Alohida servislarni boshqarish
```bash
# Faqat database
docker-compose up -d postgres

# Faqat redis
docker-compose up -d redis

# Bot ni rebuild qilish
docker-compose up -d --build bot
```

---

## 🔧 Ishlab chiqish (Development)

### Database migratsiyasini yaratish
```bash
alembic revision --autogenerate -m "migration tavsifi"
alembic upgrade head
```

### Database ni reset qilish
```bash
alembic downgrade base
alembic upgrade head
```

### Redis ni tozalash
```bash
redis-cli FLUSHALL
```

---

## 📊 Monitoring

### Bot loglarini ko'rish
```bash
tail -f logs/bot_$(date +%Y-%m-%d).log
```

### Error loglarini ko'rish
```bash
tail -f logs/errors_$(date +%Y-%m-%d).log
```

### Database connection tekshirish
```bash
docker-compose exec postgres psql -U gaming_user -d gaming_club_db -c "SELECT COUNT(*) FROM users;"
```

### Redis connection tekshirish
```bash
docker-compose exec redis redis-cli ping
```

---

## 🛡️ Production deploy

### 1. Server sozlash (Ubuntu/Debian)
```bash
# System update
sudo apt update && sudo apt upgrade -y

# Docker o'rnatish
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Docker Compose o'rnatish
sudo apt install docker-compose-plugin

# User ni docker group ga qo'shish
sudo usermod -aG docker $USER
newgrp docker
```

### 2. Loyihani deploy qilish
```bash
# Loyihani serverga ko'chirish
git clone <repository_url>
cd gaming_club_bot

# Environment sozlash
cp .env.example .env
nano .env

# Production da WEBHOOK_ENABLED=true qilish tavsiya etiladi

# Ishga tushirish
docker-compose up -d

# Auto-restart sozlash
docker update --restart unless-stopped $(docker ps -aq)
```

### 3. Nginx reverse proxy (ixtiyoriy)
```nginx
server {
    listen 80;
    server_name yourdomain.com;

    location /webhook {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### 4. SSL sertifikat (Let's Encrypt)
```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d yourdomain.com
```

---

## 🔄 Yangilanishlar

### Code yangilash
```bash
git pull origin main
docker-compose up -d --build bot
```

### Database migratsiyasi
```bash
docker-compose exec bot alembic upgrade head
```

---

## 🆘 Muammolarni hal qilish

### Bot ishlamayapti
```bash
# Loglarni tekshirish
docker-compose logs bot

# Qaytadan ishga tushirish
docker-compose restart bot
```

### Database connection error
```bash
# PostgreSQL ishlayaptimi?
docker-compose ps postgres

# Connection test
docker-compose exec postgres pg_isready
```

### Redis connection error
```bash
# Redis ishlayaptimi?
docker-compose ps redis

# Ping test
docker-compose exec redis redis-cli ping
```

---

## 📞 Qo'llab-quvvatlash

Muammolar yuzaga kelsa:
1. Loglarni tekshiring: `docker-compose logs -f`
2. Issue yarating yoki developer bilan bog'laning
3. Documentation ni qaytadan o'qing

---

## ✅ Tekshirish checklist

Deploy dan keyin quyidagilarni tekshiring:

- [ ] Bot /start buyrug'iga javob beradimi?
- [ ] Database connection ishlayaptimi?
- [ ] Redis cache ishlayaptimi?
- [ ] Admin panel ochilayaptimi?
- [ ] Majburiy obuna tizimi ishlayaptimi?
- [ ] Event yaratish ishlayaptimi?
- [ ] Loglar yozilayaptimi?

---

**Eslatma**: Production da `.env` faylini hech qachon git ga commit qilmang!
