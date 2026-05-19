# Life RPG - Atomic Habits Anime RPG

A Flask + SQLite life-gamification app that combines anime RPG progression with identity-based habit building inspired by *Atomic Habits*.

## Core Systems Implemented

- Atomic Habits engine using the 4 Laws:
  - Make it Obvious: auto daily quests + habit stacking prompts
  - Make it Attractive: RPG arcs, rank/XP/gold progression, character bonuses
  - Make it Easy: micro-habit quest pool with tiny starting actions
  - Make it Satisfying: XP/gold rewards, streaks, achievements, unlocks
- Intelligent quest auto-generation:
  - Daily quests generated each new day
  - Weekly quests generated every Monday
  - Monthly milestone generated on the 1st day of month
- Identity-based habit profile:
  - Choose identity archetype + goals
  - Future generated quests prioritize selected goals
- Adaptive difficulty:
  - consistency low -> easier quests
  - consistency high -> harder quests
  - fatigue high -> recovery-focused easy quests
- Burnout prevention:
  - fatigue score tracks strain
  - hard streaks increase fatigue
  - recovery habits prioritized when fatigue is high

## Tech Stack

- Python Flask
- SQLite
- HTML/CSS/JavaScript

## Folder Structure

```text
Habit Tracker/
  app.py
  database.py
  requirements.txt
  life_rpg.db
  templates/
    layout.html
    index.html
  static/
    css/
      style.css
    js/
      app.js
    images/
      characters/
      backgrounds/
```

## Database Schema (Main Tables)

- `player`
  - `xp`, `gold`, `streak_days`, `best_streak`, `completion_score`, `fatigue_score`
- `identity_profiles`
  - selected identity and goal categories
- `quests`
  - category, difficulty, recurrence, source (`manual`/`auto`), rewards, due/completion dates
- `habit_history`
  - completed habit records for consistency and behavior signals
- `stats`
  - category XP totals
- `achievements`
  - locked/unlocked progression
- `rewards`
  - level/xp/gold-gated reward shop items
- `characters`
  - unlockable archetypes with passive bonus categories
- `generation_log`
  - prevents duplicate daily/weekly/monthly auto generation

## Setup

1. Open PowerShell:
   ```powershell
   cd "c:\Project\Habit Tracker"
   ```
2. Activate environment (recommended working env):
   ```powershell
   .\venv\Scripts\Activate.ps1
   ```
3. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
4. Run:
   ```powershell
   python app.py
   ```
5. Open:
   - `http://127.0.0.1:5000`

## Phone Access

1. Run app:
   ```powershell
   python app.py
   ```
2. Find local IP:
   ```powershell
   ipconfig
   ```
3. Open on phone (same Wi-Fi):
   - `http://<laptop-ip>:5000`

## Sample Auto-Generated Quests

Examples the engine can generate:
- Daily:
  - `Open PSS/E and run one small test case for 10 minutes`
  - `Do 5 pushups`
  - `Habit Stack: After brushing teeth, breathe for 1 minute`
- Weekly (Monday):
  - `Weekly Milestone: Review wins and adjust next week plan`
- Monthly (1st day):
  - `Monthly Milestone: Disciplined Engineer evolution checkpoint`

## Sample Achievements

- First Quest
- 7-Day Streak
- 30-Day Streak
- Steady Flame (80% consistency)
- Engineering Mastery Path
- Recovery Sage
- Boss Slayer

## Sample Character System

- Kael Frostveil (Mentor Mage) -> Discipline bonus XP
- Rin Emberkick (Student Fighter) -> Fitness bonus XP
- Nova Gridmind (Gamer Strategist) -> Creativity bonus XP
- Pip Luckyfall (Chaotic Adventurer) -> Social bonus XP
- Sora Quietblade (Calm Swordsman) -> Discipline bonus XP
- Lumi Dawnrest (Support Healer) -> Mental Health bonus XP

## Automatic Daily Generation Logic (Summary)

The app performs this on dashboard load:

1. Determine if today already has generated quests (`generation_log`).
2. Read identity goals + ignored categories + fatigue and consistency signals.
3. Select quest pools per category (engineering, fitness, mental, etc.).
4. Avoid recent duplicates using recent quest title history.
5. Generate daily micro-habits first, weekly on Mondays, monthly on day 1.
6. If fatigue high, downgrade hard quests and inject recovery tasks.

## Notes

- Placeholder character/background image paths are safe to replace with your own original non-copyrighted art.
- App remains functional if image files are missing.
## Profile Picture Upload System

### Backend Routes

- `POST /upload-profile-image`
  - field name: `profile_image`
  - validates extension and file size
  - crops/resizes/compresses to `256x256` WEBP
  - saves to `static/uploads/profile_pictures/`
  - stores path in DB
- `POST /remove-profile-image`
  - resets to placeholder
  - clears saved file path

### Player Fields Added

- `profile_image_path` (TEXT)
- `avatar_type` (TEXT)
- `avatar_last_updated` (TEXT)

### Upload Folder

- `static/uploads/profile_pictures/`

### Placeholder Avatar

- `static/images/placeholder_avatar.svg`

### Security

- allowed extensions: `.png`, `.jpg`, `.jpeg`, `.webp`
- max upload size: `5MB`
- secure filename handling + unique output filename
- image processing only; executable uploads are blocked by extension checks

### Frontend

- choose avatar from local files / phone gallery
- drag-and-drop upload support
- preview before save
- reset avatar
- instant avatar refresh without full page reload

## Minimal Calm UI Redesign (New)

### New UI Structure

- `templates/layout.html`
- `templates/index.html`
- `templates/onboarding.html`
- `templates/components/_profile.html`
- `templates/components/_xp.html`
- `templates/components/_quests.html`
- `static/css/style.css`
- `static/js/app.js`

### UX Changes

- Simplified dashboard: profile, today quests, XP progress, streak, one message
- Bottom mobile navigation: Home, Quests, Character, Progress, Settings
- Advanced stats moved behind expandable `details` blocks
- Floating action button for quick jump to quest area
- Calm theme system with dark/light mode and persistent settings
- Optional sound placeholders (toggle in settings)
- Onboarding flow (`/onboarding`) for first-time setup

### Onboarding Flow

1. Welcome
2. Character name
3. Current self reflection
4. Ideal self selection
5. Habit focus goals
6. Generate life path

### Mockup Description (Sample Screens)

- **Home Screen**: soft dark background, centered profile card, minimal XP bar, short motivation line.
- **Quest Screen**: compact stack of clean quest cards with one-tap `Done` action.
- **Character Screen**: large portrait, growth path text, strongest stats chips, avatar uploader.
- **Progress Screen**: collapsed advanced sections to avoid overload.
- **Settings Screen**: simple light/dark + sound toggles with clean reward list.


## Ability System (Psychological RPG Traits)

### New Tables

- `abilities`
- `player_abilities`
- `equipped_abilities`
- `ability_usage_history`
- `cooldowns`

### Starter Abilities Included

- Focus: `Flow State`, `Deep Focus`
- Discipline: `Momentum`, `Iron Discipline`
- Resilience: `Second Wind`, `Unbreakable`
- Engineering: `System Analysis`, `Automation Mindset`
- Creativity: `Adaptive Thinker`
- Social: `Social Courage`
- Recovery: `Calm Mind`

### Equip Rules

- 1 Signature slot
- 2 Secondary slots

### Routes Added

- `POST /abilities/equip`
- `POST /abilities/activate`

### Unlock Logic (Examples)

- 7-day streak -> Momentum
- 30 completed quests -> Deep Focus
- Engineering stat 150+ -> System Analysis
- Best streak 45 -> Unbreakable

### Ability Effects Integrated

- XP category bonuses (Engineering/Social/Recovery/Focus)
- Streak protection behavior (Iron Discipline)
- Burnout accumulation reduction (Unbreakable)
- Active boost windows with cooldown table (Flow State)

### Sample Progression Path

- Deep Work Build:
  - Signature: Deep Focus
  - Secondary: Momentum
  - Secondary: Flow State

- Recovery Build:
  - Signature: Calm Mind
  - Secondary: Second Wind
  - Secondary: Unbreakable

## Marketplace + Navigation Redesign (Latest)

### Dedicated Routes / Screens

- `/home`
- `/quests`
- `/character`
- `/skills`
- `/abilities`
- `/marketplace`
- `/inventory`
- `/progress`
- `/settings`

### New Economy / Shop Tables

- `currencies`
- `items`
- `inventory`
- `loot_drops`
- `equipped_cosmetics`
- `marketplace_rotation`
- `daily_rewards`
- `event_rewards`

## Schedule-Aware Day Monitoring + Notifications (New)

### Added Pages/Flows

- `Settings` now includes:
  - Work schedule editor (default Mon-Fri, 08:00-17:00, Asia/Manila)
  - Lunch break + sleep target
  - Reminder times
  - Notification controls (browser/in-app, quiet hours, streak reminder)
- `Home` now includes:
  - Current day phase
  - Work-mode-friendly suggestions
  - Quick work progress note logger

### Day Phases

- Morning Preparation
- Work Mode
- Lunch / Recovery
- After Work
- Night Reset

### Notification System

- Browser notifications via Notification API
- In-app fallback reminder toasts when browser notifications are blocked
- Quiet hours to avoid spam during work windows
- Streak protection reminder when no quest was completed yet

### PWA Support

- `static/manifest.json`
- `static/js/sw.js`
- `static/offline.html`
- Installable mobile app behavior on supported browsers

## Healthy Bad Habit / Penalty System (New)

- Log bad habits from Settings with:
  - habit type
  - severity (Low/Medium/High)
  - trigger
  - reflection
  - replacement action
- Soft penalties only:
  - small XP reduction
  - temporary fatigue increase
  - temporary debuff
- Automatic recovery quest generation
- Completing recovery quests removes debuffs and gives recovery rewards
- Positive language only (no shame-based messaging)

## Security + Auth (New)

- User authentication:
  - `/auth/register`
  - `/auth/login`
  - `/auth/logout`
- Password hashing via Werkzeug security helpers
- Session-protected routes via `@login_required`
- Private pages require authenticated session

## Deployment (Outside Home Network)

### Render (Beginner Friendly)

1. Push project to GitHub.
2. Create a new Render Web Service.
3. Build command:
   - `pip install -r requirements.txt`
4. Start command:
   - `gunicorn app:app`
5. Add env vars:
   - `SECRET_KEY=<long-random-string>`
   - `PORT` (Render sets this automatically)
6. Deploy and open Render URL from phone/desktop.

### Railway (Beginner Friendly)

1. New project from GitHub repo.
2. Set start command:
   - `gunicorn app:app`
3. Add `SECRET_KEY` env var.
4. Deploy and use Railway-generated URL.

### PythonAnywhere

1. Upload code and create virtualenv.
2. Install requirements.
3. Configure WSGI to point to `app:app`.
4. Add `SECRET_KEY` in environment config.

## SQLite vs PostgreSQL

- SQLite is ideal for local and learning use.
- On some free cloud hosts, SQLite files may not persist reliably.
- For production reliability, migrate to PostgreSQL.
- Optional Postgres driver is listed in `requirements.txt` as a commented line.

### Core Marketplace Features Added

- Arc Points currency (renamable via DB `display_name`)
- Marketplace featured rotation and item catalog
- Inventory ownership tracking
- Equip cosmetic items by slot (frame/aura/title/wallpaper)
- Daily reward claim endpoint
- Quest completion currency rewards
- Lightweight loot drop chance on quest completion

### New Endpoints

- `POST /claim-daily-reward`
- `POST /marketplace/buy/<item_id>`
- `POST /inventory/equip`

### Sample Marketplace Items

- Focus Crystal (booster)
- Engineer's Blueprint (collectible)
- Momentum Charm (effect)
- Discipline Fragment (cosmetic)
- Rare Aura Shard (legendary cosmetic)
- Bronze Frame, Elite Blue Aura, Mythic Purple Glow
- Systems Apprentice title
- Night City Wallpaper

### UI/UX Redesign Notes

- Separate pages per nav button (no giant single-page dashboard)
- Persistent mobile bottom nav
- Calm dark theme with muted purple/blue accents
- Lightweight transitions and subtle glow
- Compact mobile quest/shop cards

### Mockup Descriptions

- **Home**: profile + today quests + XP + one motivation message only.
- **Marketplace**: featured strip then clean categorized item cards with buy actions.
- **Inventory**: equipped cosmetics at top, owned loot list below with equip controls.
- **Progress**: concise completion bar + achievements.
- **Settings**: theme/sound toggle and claimable rewards.
