# Gaming Club Bot - TODO List

## ✅ Bajarilgan (Sprint 1 - Foundation)

### Core Infrastructure
- [x] Project structure setup
- [x] Requirements.txt with all dependencies
- [x] Environment configuration (.env.example)
- [x] Core config module (Pydantic Settings)
- [x] Database setup (SQLAlchemy async)
- [x] Redis client wrapper
- [x] Logger configuration (Loguru)
- [x] Docker Compose setup
- [x] Dockerfile
- [x] Alembic configuration

### Database Models (✅ COMPLETE)
- [x] User model (with ELO, league, stats)
- [x] GameProfile model (game-specific IDs)
- [x] Subscription model (mandatory channels)
- [x] Event model (tournaments)
- [x] EventParticipant model
- [x] Match model (with results, scores)
- [x] MatchScreenshot model
- [x] Dispute model
- [x] EloHistory model
- [x] Notification model
- [x] Ban model

### Utils
- [x] ELO calculator with expected score
- [x] Bracket generator (Single Elimination, Round Robin, Group Stage)
- [x] Bracket match dataclass

### Documentation
- [x] README.md
- [x] DEPLOYMENT.md
- [x] PROJECT_STRUCTURE.md
- [x] TODO.md (this file)

---

## 🔨 Keyingi qadamlar (Sprint 1 - MVP)

### 1. Bot Handlers (Priority: HIGH)
```python
# bot/handlers/user.py
- [ ] /start command - registration
- [ ] /profile command - view stats
- [ ] /help command
- [ ] Profile setup (add game IDs)
- [ ] View leaderboard
```

```python
# bot/handlers/tournament.py
- [ ] List active tournaments
- [ ] Register for tournament
- [ ] View tournament bracket
- [ ] Submit match result
- [ ] Confirm opponent's result
- [ ] Dispute result
```

```python
# bot/handlers/admin.py
- [ ] Admin panel menu
- [ ] Create event
- [ ] Start tournament (generate bracket)
- [ ] View participants
- [ ] Manage subscriptions
- [ ] Ban/unban users
- [ ] Broadcast messages
```

### 2. Keyboards (Priority: HIGH)
```python
# bot/keyboards/user_kb.py
- [ ] Main menu keyboard
- [ ] Profile keyboard
- [ ] Tournament list keyboard
```

```python
# bot/keyboards/admin_kb.py
- [ ] Admin panel keyboard
- [ ] Event management keyboard
- [ ] User management keyboard
```

```python
# bot/keyboards/tournament_kb.py
- [ ] Event registration keyboard
- [ ] Match result keyboard
- [ ] Dispute keyboard
```

### 3. Middlewares (Priority: HIGH)
```python
# bot/middlewares/auth.py
- [ ] Get or create user
- [ ] Update last_activity
- [ ] Check if banned
```

```python
# bot/middlewares/subscription.py
- [ ] Check mandatory subscription
- [ ] Cache subscription check
- [ ] Show subscription buttons
```

```python
# bot/middlewares/rate_limit.py
- [ ] Redis-based rate limiting
- [ ] Anti-spam protection
```

### 4. FSM States (Priority: MEDIUM)
```python
# bot/states/user_states.py
- [ ] Registration states
- [ ] Add game ID states
```

```python
# bot/states/event_states.py
- [ ] Event creation flow
- [ ] Event editing flow
```

```python
# bot/states/match_states.py
- [ ] Submit result states
- [ ] Upload screenshot states
- [ ] Dispute filing states
```

### 5. Additional Utils (Priority: MEDIUM)
```python
# bot/utils/image_gen.py
- [ ] Generate bracket image (Pillow)
- [ ] Generate stats image
- [ ] Tournament card image
```

```python
# bot/utils/scheduler.py
- [ ] Tournament start reminder (24h, 1h before)
- [ ] Match reminder (30min, 5min before)
- [ ] Result reminder (15min after match)
- [ ] Weekly leaderboard announcement
```

```python
# bot/utils/helpers.py
- [ ] Format user mention
- [ ] Format match result
- [ ] Format date/time
- [ ] Validate game ID
```

### 6. Database Migrations (Priority: HIGH)
```bash
- [ ] Create initial migration
- [ ] Test migration up/down
- [ ] Add indexes for performance
```

### 7. Integration & Testing (Priority: MEDIUM)
```python
- [ ] Connect handlers to main.py
- [ ] Register all routers
- [ ] Test basic flow end-to-end
- [ ] Create .env with test data
```

---

## 📋 Sprint 2 - Core Features

### Screenshot Anti-Cheat
- [ ] Require screenshots from both players
- [ ] Compare screenshot metadata
- [ ] Admin review interface
- [ ] Auto-detect mismatches

### Dispute System
- [ ] File dispute button
- [ ] Admin/moderator review panel
- [ ] Resolution actions (favor player, rematch, ban)
- [ ] Notification on resolution

### Notification Scheduler
- [ ] APScheduler integration
- [ ] Schedule tournament reminders
- [ ] Schedule match reminders
- [ ] Schedule result reminders
- [ ] Weekly leaderboard auto-post

### Additional Formats
- [ ] Double Elimination bracket
- [ ] Group Stage with playoffs
- [ ] Proper bye handling

---

## 📋 Sprint 3 - Advanced Features

### Liga System
- [ ] Auto-calculate league based on ELO
- [ ] League badges/emoji
- [ ] Weekly league updates
- [ ] Promotion/demotion notifications

### Ban & Strike System
- [ ] Issue warning (strike)
- [ ] Auto-ban after 3 strikes
- [ ] Temporary ban (1/7/30 days)
- [ ] Permanent ban
- [ ] Ban appeals

### Broadcast System
- [ ] Send to all users
- [ ] Segment by game type
- [ ] Segment by league
- [ ] Media support (images, videos)
- [ ] Flood control

### Statistics
- [ ] Personal stats page
- [ ] Global leaderboard
- [ ] Game-specific leaderboards
- [ ] Weekly/Monthly/All-time views
- [ ] Win rate, streak, etc.

---

## 📋 Sprint 4 - Polish & Production

### Swiss System Format
- [ ] Swiss pairing algorithm
- [ ] Matchmaking based on scores
- [ ] Tie-breaker rules

### Web Admin Panel (FastAPI)
- [ ] API endpoints for admin
- [ ] Web UI (optional - HTML templates)
- [ ] OAuth login
- [ ] Dashboard with stats

### Monitoring
- [ ] Prometheus metrics
- [ ] Grafana dashboards
- [ ] Alert on errors
- [ ] Performance monitoring

### CI/CD
- [ ] GitHub Actions workflow
- [ ] Auto-deploy on push
- [ ] Run tests before deploy
- [ ] Database backup automation

### Tests
- [ ] Unit tests (pytest)
- [ ] Integration tests
- [ ] API tests
- [ ] Load tests

---

## 🐛 Known Issues & Improvements

- [ ] Add proper error handling everywhere
- [ ] Add retry logic for Telegram API calls
- [ ] Optimize database queries (indexes, eager loading)
- [ ] Add caching for frequently accessed data
- [ ] Improve logging (add request IDs)
- [ ] Add API documentation (OpenAPI/Swagger)
- [ ] Add database backup strategy
- [ ] Add health check endpoints
- [ ] Add graceful shutdown handling
- [ ] Add webhook mode support (for production)

---

## 💡 Future Ideas

- [ ] Payment integration (Click/Payme) for entry fees
- [ ] Sponsor integration
- [ ] Team tournaments (5v5)
- [ ] Tournament templates
- [ ] Player reputation system
- [ ] Coaching/mentoring features
- [ ] Replay/VOD upload
- [ ] Mobile app (optional)
- [ ] Multi-language support
- [ ] Voice chat integration

---

## 📞 Qachon yordam kerak?

Agar quyidagi mavzularda yordam kerak bo'lsa, so'rang:

1. **Telegram Bot API** - Specific features (inline buttons, file handling, etc.)
2. **Database Optimization** - Query performance, indexing
3. **Docker/Deploy Issues** - Container problems, networking
4. **Algorithm Questions** - Bracket pairing, ELO edge cases
5. **Architecture Decisions** - Best practices, patterns

---

**Current Status**: Foundation complete (models, config, utils) ✅
**Next Focus**: Handlers, Keyboards, Middlewares (Sprint 1 MVP)
**Timeline**: Sprint 1 (1-2 hafta), then Sprint 2

Keyingi qadamni boshlashga tayormiz! 🚀
