# Gaming Club Bot - Loyiha strukturasi

## 📁 Fayl tuzilmasi

```
gaming_club_bot/
│
├── 📂 core/                          # Asosiy konfiguratsiya
│   ├── __init__.py
│   ├── config.py                    # Settings va environment
│   ├── database.py                  # Database connection
│   ├── redis_client.py              # Redis client
│   └── logger.py                    # Logging setup
│
├── 📂 api/                           # Backend API (FastAPI)
│   ├── __init__.py
│   ├── 📂 models/                   # SQLAlchemy models
│   │   ├── __init__.py
│   │   ├── user.py                  # User, GameProfile, enums
│   │   ├── subscription.py          # Subscription channels
│   │   ├── event.py                 # Event, EventParticipant
│   │   ├── match.py                 # Match, MatchScreenshot
│   │   ├── dispute.py               # Dispute handling
│   │   ├── elo.py                   # ELO history
│   │   ├── notification.py          # Notifications
│   │   └── ban.py                   # Ban/warning records
│   │
│   ├── 📂 schemas/                  # Pydantic schemas
│   │   └── __init__.py
│   │
│   └── 📂 routers/                  # API endpoints
│       └── __init__.py
│
├── 📂 bot/                           # Telegram bot
│   ├── __init__.py
│   ├── 📂 handlers/                 # Message handlers
│   │   ├── __init__.py
│   │   ├── user.py                  # User commands (/start, /profile)
│   │   ├── tournament.py            # Tournament participation
│   │   ├── admin.py                 # Admin panel
│   │   └── moderator.py             # Moderator functions
│   │
│   ├── 📂 keyboards/                # Inline keyboards
│   │   ├── __init__.py
│   │   ├── user_kb.py              # User keyboards
│   │   ├── admin_kb.py             # Admin keyboards
│   │   └── tournament_kb.py        # Tournament keyboards
│   │
│   ├── 📂 middlewares/              # Middlewares
│   │   ├── __init__.py
│   │   ├── auth.py                 # Authentication
│   │   ├── subscription.py         # Subscription check
│   │   └── rate_limit.py           # Rate limiting
│   │
│   ├── 📂 states/                   # FSM States
│   │   ├── __init__.py
│   │   ├── user_states.py          # User registration states
│   │   ├── event_states.py         # Event creation states
│   │   └── match_states.py         # Match result states
│   │
│   └── 📂 utils/                    # Utility functions
│       ├── __init__.py
│       ├── elo.py                  # ELO calculator ✅
│       ├── bracket.py              # Bracket generator ✅
│       ├── image_gen.py            # Image generation
│       ├── scheduler.py            # APScheduler tasks
│       └── helpers.py              # Helper functions
│
├── 📂 alembic/                      # Database migrations
│   ├── env.py                       # Alembic environment ✅
│   ├── script.py.mako              # Migration template ✅
│   └── 📂 versions/                # Migration files
│
├── 📂 static/                       # Static files
│   └── 📂 images/
│       ├── 📂 brackets/            # Bracket images
│       └── 📂 stats/               # Stats images
│
├── 📂 logs/                         # Log files
│   ├── bot_YYYY-MM-DD.log
│   └── errors_YYYY-MM-DD.log
│
├── 📄 main.py                       # Main entry point ✅
├── 📄 requirements.txt              # Python dependencies ✅
├── 📄 .env.example                  # Environment template ✅
├── 📄 .gitignore                    # Git ignore ✅
├── 📄 alembic.ini                   # Alembic config ✅
├── 📄 docker-compose.yml            # Docker compose ✅
├── 📄 Dockerfile                    # Docker image ✅
├── 📄 README.md                     # Project readme ✅
├── 📄 DEPLOYMENT.md                 # Deployment guide ✅
└── 📄 PROJECT_STRUCTURE.md          # This file ✅
```

---

## 🏗️ Arxitektura

### 1. **Core Layer** (core/)
- Konfiguratsiya va global sozlamalar
- Database va Redis connection management
- Logging setup

### 2. **Data Layer** (api/models/)
- SQLAlchemy ORM modellari
- Database sxemasi va relationships
- Business logic (properties, methods)

### 3. **API Layer** (api/routers/ va api/schemas/)
- REST API endpoints (FastAPI)
- Request/Response schemas (Pydantic)
- Kelajakda web admin panel uchun

### 4. **Bot Layer** (bot/)
- Telegram bot handlers
- User interaction logic
- FSM state management
- Keyboards va UI

### 5. **Utils Layer** (bot/utils/)
- ELO reyting hisoblash
- Bracket generation
- Image generation
- Scheduler tasks

---

## 📊 Database Schema

### Tables:
1. **users** - Foydalanuvchilar
2. **game_profiles** - O'yin profillar (PUBG ID, MLBB ID, etc.)
3. **subscriptions** - Majburiy obuna kanallar
4. **events** - Turnirlar/Eventlar
5. **event_participants** - Event ishtirokchilari
6. **matches** - O'yinlar
7. **match_screenshots** - Screenshot proof
8. **disputes** - E'tirozlar
9. **elo_history** - ELO o'zgarish tarixi
10. **notifications** - Eslatmalar
11. **bans** - Ban va ogohlantirish yozuvlari

---

## 🔄 Data Flow

### User Registration:
```
User /start 
  → AuthMiddleware (create/get user)
  → SubscriptionMiddleware (check subscription)
  → UserHandler (show menu)
```

### Event Creation (Admin):
```
Admin creates event
  → EventState FSM
  → Validate input
  → Save to database
  → Send announcement to channel
```

### Tournament Flow:
```
1. Registration → EventParticipant created
2. Start tournament → Generate bracket
3. Create matches → Match records
4. Players submit results → Screenshots
5. Confirm/Dispute → Admin review
6. Update ELO → EloHistory records
7. Next round → Generate new matches
8. Final → Award winners
```

---

## 🛠️ Tech Stack Details

| Component | Technology | Purpose |
|-----------|------------|---------|
| Bot Framework | aiogram 3.x | Telegram bot API |
| Web Framework | FastAPI | REST API backend |
| Database | PostgreSQL 15+ | Primary data storage |
| Cache | Redis 7+ | Session, rate limiting |
| ORM | SQLAlchemy 2.0 | Database queries |
| Migrations | Alembic | Schema versioning |
| Scheduler | APScheduler | Reminders, cron jobs |
| Images | Pillow | Bracket generation |
| Logging | Loguru | Structured logging |
| Deploy | Docker Compose | Container orchestration |

---

## 📝 Naming Conventions

### Files:
- **snake_case** - Python files: `user_handler.py`
- **PascalCase** - Classes: `UserProfile`, `EloCalculator`
- **SCREAMING_SNAKE_CASE** - Constants: `MAX_PARTICIPANTS`

### Database:
- **snake_case** - Tables: `users`, `event_participants`
- **snake_case** - Columns: `telegram_id`, `created_at`

### Functions:
- **snake_case** - Functions: `get_user_profile()`, `calculate_elo()`
- **Async prefix** - Async functions bazan

---

## 🚀 Development Roadmap

### Sprint 1 - MVP (Core) ✅
- [x] Project structure
- [x] Database models
- [x] Core configuration
- [x] ELO calculator
- [x] Bracket generator
- [ ] User handlers
- [ ] Admin handlers
- [ ] Subscription middleware

### Sprint 2 - Features
- [ ] Screenshot system
- [ ] Dispute handling
- [ ] Notification scheduler
- [ ] Image generation
- [ ] Round Robin format

### Sprint 3 - Advanced
- [ ] Liga system
- [ ] Group Stage format
- [ ] Broadcast system
- [ ] Ban system
- [ ] Leaderboard

### Sprint 4 - Polish
- [ ] Swiss System
- [ ] Web admin panel
- [ ] Monitoring (Grafana)
- [ ] CI/CD pipeline
- [ ] Tests

---

## 📚 Key Design Decisions

1. **Async everywhere** - SQLAlchemy async, aiogram async, FastAPI async
2. **Type hints** - Pydantic va SQLAlchemy 2.0 Mapped types
3. **Separation of concerns** - Layers clearly separated
4. **FSM for complex flows** - Event creation, match results
5. **Redis for cache** - Subscription checks, rate limiting
6. **Docker for deploy** - Easy deployment, isolation
7. **Alembic for migrations** - Version controlled schema
8. **Loguru for logging** - Beautiful, structured logs

---

Bu structure senior-level professional loyiha uchun optimal!
