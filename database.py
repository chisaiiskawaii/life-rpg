import os
import sqlite3
from datetime import date, datetime, timedelta

BASE_DIR = os.path.dirname(__file__)
DB_PATH = os.path.join(BASE_DIR, "life_rpg.db")

CATEGORIES = [
    "Engineering",
    "Fitness",
    "Social",
    "Discipline",
    "Creativity",
    "Mental Health",
    "Finance",
    "Learning",
]

DIFFICULTY_XP = {"Easy": 10, "Medium": 25, "Hard": 50, "Boss": 100}
DIFFICULTY_GOLD = {"Easy": 5, "Medium": 12, "Hard": 24, "Boss": 50}

IDENTITY_ARCHETYPES = [
    "Disciplined Engineer",
    "Elite Athlete",
    "Confident Speaker",
    "Deep Work Specialist",
    "Healthy Adult",
    "Calm Strategist",
]

ANIME_MESSAGES = [
    "Even heroes train daily.",
    "Small steps create legendary results.",
    "Consistency beats motivation.",
    "Today’s training builds tomorrow’s power.",
]

DAILY_MARKET_ITEM_POOL = [
    ("Zen Circuit Sigil", "Cosmetics", "Rare", "A calm techno sigil for focused sessions.", 95, "none", 0),
    ("Dawn Resolve Emblem", "Titles", "Epic", "Title reward for steady morning momentum.", 140, "none", 0),
    ("Skyline Study Theme", "Themes", "Rare", "Soft blue UI tint inspired by city dawn.", 110, "none", 0),
    ("Distraction Ward Token", "Boosters", "Rare", "Small temporary focus reinforcement.", 85, "xp_boost", 0.08),
    ("Night Bloom Aura", "Profile Customization", "Legendary", "Elegant aura with subtle shimmer.", 260, "none", 0),
    ("Recovery Lantern", "Effects", "Common", "Gentle visual reminder to rest and recover.", 50, "none", 0),
    ("Engineer's Echo Badge", "Collectibles", "Epic", "A collectible mark of structured thinking.", 155, "none", 0),
]

ENGINEERING_POOL = [
    "Open PSS/E and run one small test case for 10 minutes",
    "Write a tiny Python automation snippet (10-15 min)",
    "Review one QA/QC checklist item and improve notes",
    "Read 5 pages of power system theory",
    "Debug one small script issue",
    "Build one mini coding utility for your workflow",
    "Practice Power BI with one chart improvement",
    "Document one engineering concept in your notes",
]

FITNESS_POOL = [
    "Do 5 pushups",
    "Jog for 5 minutes",
    "Stretch for 4 minutes",
    "Practice basketball dribbling for 8 minutes",
    "Walk outside for 10 minutes",
    "Mobility routine for 5 minutes",
    "Swim or water movement for 10 minutes",
    "Home workout: 1 short set",
]

MENTAL_POOL = [
    "Breathe slowly for 2 minutes",
    "Journal for 3 minutes",
    "Get 10 minutes of sunlight",
    "Clean workspace for 5 minutes",
    "No doomscrolling for 30 minutes",
    "Send one check-in message to a friend",
    "Listen to relaxing music for 10 minutes",
    "Drink 2 glasses of water",
]

GENERAL_POOL = {
    "Social": [
        "Start one meaningful conversation",
        "Send one thank-you message",
        "Practice speaking for 3 minutes",
    ],
    "Discipline": [
        "Start a 10-minute deep work sprint",
        "Prepare tomorrow task list",
        "Remove one distraction from workspace",
    ],
    "Creativity": [
        "Brainstorm 3 new ideas",
        "Create one tiny sketch or concept",
        "Write 5 lines of creative writing",
    ],
    "Finance": [
        "Review one expense and categorize it",
        "Save a small amount today",
        "Read one short finance tip",
    ],
    "Learning": [
        "Study for 10 minutes",
        "Review one concept from recent learning",
        "Watch one educational clip and note 1 insight",
    ],
}


def get_db():
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA busy_timeout=10000")
    return conn


def table_has_column(conn, table_name, column_name):
    rows = conn.execute(f"PRAGMA table_info({table_name})").fetchall()
    return any(r["name"] == column_name for r in rows)


def ensure_column(conn, table_name, column_name, definition_sql):
    if not table_has_column(conn, table_name, column_name):
        conn.execute(f"ALTER TABLE {table_name} ADD COLUMN {column_name} {definition_sql}")


def init_db():
    conn = get_db()
    cur = conn.cursor()

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS player (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            xp INTEGER NOT NULL DEFAULT 0,
            gold INTEGER NOT NULL DEFAULT 0,
            streak_days INTEGER NOT NULL DEFAULT 0,
            best_streak INTEGER NOT NULL DEFAULT 0,
            completion_score REAL NOT NULL DEFAULT 0,
            fatigue_score INTEGER NOT NULL DEFAULT 0,
            last_streak_date TEXT,
            active_character_id INTEGER,
            profile_image_path TEXT,
            avatar_type TEXT NOT NULL DEFAULT 'custom',
            avatar_last_updated TEXT,
            onboarding_completed INTEGER NOT NULL DEFAULT 0,
            theme_mode TEXT NOT NULL DEFAULT 'dark',
            sound_enabled INTEGER NOT NULL DEFAULT 1
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS identity_profiles (
            id INTEGER PRIMARY KEY,
            identity_name TEXT NOT NULL,
            goals TEXT NOT NULL,
            updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS stats (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL UNIQUE,
            value INTEGER NOT NULL DEFAULT 0
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS quests (
            id INTEGER PRIMARY KEY,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            category TEXT NOT NULL,
            difficulty TEXT NOT NULL,
            xp_reward INTEGER NOT NULL,
            gold_reward INTEGER NOT NULL DEFAULT 0,
            recurrence TEXT NOT NULL DEFAULT 'daily',
            quest_source TEXT NOT NULL DEFAULT 'manual',
            due_date TEXT,
            status TEXT NOT NULL DEFAULT 'pending',
            completed_at TEXT,
            created_at TEXT
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS habit_history (
            id INTEGER PRIMARY KEY,
            quest_id INTEGER,
            category TEXT NOT NULL,
            difficulty TEXT NOT NULL,
            was_completed INTEGER NOT NULL,
            completed_on TEXT NOT NULL,
            duration_hint_minutes INTEGER NOT NULL DEFAULT 0,
            intensity INTEGER NOT NULL DEFAULT 1,
            FOREIGN KEY (quest_id) REFERENCES quests(id)
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS achievements (
            id INTEGER PRIMARY KEY,
            code TEXT NOT NULL UNIQUE,
            name TEXT NOT NULL,
            description TEXT NOT NULL,
            unlocked INTEGER NOT NULL DEFAULT 0,
            unlocked_at TEXT
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS rewards (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            description TEXT NOT NULL,
            required_level INTEGER NOT NULL DEFAULT 1,
            required_xp INTEGER NOT NULL DEFAULT 0,
            gold_cost INTEGER NOT NULL DEFAULT 0,
            claimed INTEGER NOT NULL DEFAULT 0,
            claimed_at TEXT
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS characters (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            role_class TEXT NOT NULL,
            avatar_path TEXT NOT NULL,
            bonus_category TEXT NOT NULL,
            bonus_percent INTEGER NOT NULL,
            unlock_condition TEXT NOT NULL,
            unlock_min_level INTEGER NOT NULL DEFAULT 1,
            unlocked INTEGER NOT NULL DEFAULT 0
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS generation_log (
            id INTEGER PRIMARY KEY,
            generated_date TEXT,
            week_key TEXT,
            month_key TEXT,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS abilities (
            id INTEGER PRIMARY KEY,
            code TEXT NOT NULL UNIQUE,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            rarity TEXT NOT NULL,
            ability_type TEXT NOT NULL,
            quote TEXT NOT NULL,
            effect_text TEXT NOT NULL,
            unlock_condition TEXT NOT NULL
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS player_abilities (
            id INTEGER PRIMARY KEY,
            ability_id INTEGER NOT NULL,
            unlocked INTEGER NOT NULL DEFAULT 0,
            level INTEGER NOT NULL DEFAULT 1,
            usage_count INTEGER NOT NULL DEFAULT 0,
            unlocked_at TEXT,
            FOREIGN KEY (ability_id) REFERENCES abilities(id)
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS equipped_abilities (
            id INTEGER PRIMARY KEY,
            slot_type TEXT NOT NULL UNIQUE,
            player_ability_id INTEGER,
            FOREIGN KEY (player_ability_id) REFERENCES player_abilities(id)
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS ability_usage_history (
            id INTEGER PRIMARY KEY,
            player_ability_id INTEGER NOT NULL,
            event_type TEXT NOT NULL,
            value_delta REAL NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (player_ability_id) REFERENCES player_abilities(id)
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS cooldowns (
            id INTEGER PRIMARY KEY,
            ability_code TEXT NOT NULL UNIQUE,
            available_at TEXT
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS currencies (
            id INTEGER PRIMARY KEY,
            code TEXT NOT NULL UNIQUE,
            display_name TEXT NOT NULL,
            balance INTEGER NOT NULL DEFAULT 0
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY,
            code TEXT NOT NULL UNIQUE,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            rarity TEXT NOT NULL,
            description TEXT NOT NULL,
            price INTEGER NOT NULL DEFAULT 0,
            effect_type TEXT,
            effect_value REAL NOT NULL DEFAULT 0
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS inventory (
            id INTEGER PRIMARY KEY,
            item_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL DEFAULT 1,
            acquired_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (item_id) REFERENCES items(id)
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS equipped_cosmetics (
            id INTEGER PRIMARY KEY,
            slot_type TEXT NOT NULL UNIQUE,
            item_id INTEGER,
            FOREIGN KEY (item_id) REFERENCES items(id)
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS loot_drops (
            id INTEGER PRIMARY KEY,
            item_id INTEGER NOT NULL,
            source TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (item_id) REFERENCES items(id)
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS marketplace_rotation (
            id INTEGER PRIMARY KEY,
            item_id INTEGER NOT NULL,
            featured INTEGER NOT NULL DEFAULT 0,
            starts_at TEXT,
            ends_at TEXT,
            FOREIGN KEY (item_id) REFERENCES items(id)
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS daily_rewards (
            id INTEGER PRIMARY KEY,
            reward_date TEXT NOT NULL UNIQUE,
            amount INTEGER NOT NULL DEFAULT 0,
            claimed INTEGER NOT NULL DEFAULT 0
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS event_rewards (
            id INTEGER PRIMARY KEY,
            event_name TEXT NOT NULL,
            item_id INTEGER,
            currency_amount INTEGER NOT NULL DEFAULT 0,
            unlock_condition TEXT NOT NULL,
            claimed INTEGER NOT NULL DEFAULT 0,
            FOREIGN KEY (item_id) REFERENCES items(id)
        )
        """
    )

    ensure_column(conn, "player", "gold", "INTEGER NOT NULL DEFAULT 0")
    ensure_column(conn, "player", "best_streak", "INTEGER NOT NULL DEFAULT 0")
    ensure_column(conn, "player", "completion_score", "REAL NOT NULL DEFAULT 0")
    ensure_column(conn, "player", "fatigue_score", "INTEGER NOT NULL DEFAULT 0")
    ensure_column(conn, "player", "active_character_id", "INTEGER")
    ensure_column(conn, "player", "profile_image_path", "TEXT")
    ensure_column(conn, "player", "avatar_type", "TEXT NOT NULL DEFAULT 'custom'")
    ensure_column(conn, "player", "avatar_last_updated", "TEXT")
    ensure_column(conn, "player", "onboarding_completed", "INTEGER NOT NULL DEFAULT 0")
    ensure_column(conn, "player", "theme_mode", "TEXT NOT NULL DEFAULT 'dark'")
    ensure_column(conn, "player", "sound_enabled", "INTEGER NOT NULL DEFAULT 1")

    ensure_column(conn, "quests", "recurrence", "TEXT NOT NULL DEFAULT 'daily'")
    ensure_column(conn, "quests", "type", "TEXT NOT NULL DEFAULT 'daily'")
    ensure_column(conn, "quests", "quest_source", "TEXT NOT NULL DEFAULT 'manual'")
    ensure_column(conn, "quests", "gold_reward", "INTEGER NOT NULL DEFAULT 0")
    ensure_column(conn, "quests", "due_date", "TEXT")
    ensure_column(conn, "quests", "completed_at", "TEXT")
    ensure_column(conn, "quests", "created_at", "TEXT")
    conn.execute("UPDATE quests SET created_at = COALESCE(created_at, CURRENT_TIMESTAMP)")

    ensure_column(conn, "rewards", "required_level", "INTEGER NOT NULL DEFAULT 1")
    ensure_column(conn, "rewards", "required_xp", "INTEGER NOT NULL DEFAULT 0")
    ensure_column(conn, "rewards", "gold_cost", "INTEGER NOT NULL DEFAULT 0")
    ensure_column(conn, "rewards", "claimed", "INTEGER NOT NULL DEFAULT 0")
    ensure_column(conn, "rewards", "claimed_at", "TEXT")

    if table_has_column(conn, "rewards", "cost_type") and table_has_column(conn, "rewards", "cost"):
        conn.execute("UPDATE rewards SET required_xp = cost WHERE cost_type = 'xp' AND required_xp = 0")
        conn.execute("UPDATE rewards SET required_level = cost WHERE cost_type = 'level' AND required_level = 1")
    if table_has_column(conn, "rewards", "unlocked"):
        conn.execute("UPDATE rewards SET claimed = unlocked WHERE claimed = 0")

    conn.execute("UPDATE rewards SET gold_cost = CASE WHEN gold_cost = 0 THEN 20 + required_level * 25 ELSE gold_cost END")

    conn.commit()
    seed_initial_data(conn)
    seed_ability_data(conn)
    seed_marketplace_data(conn)
    conn.close()


def seed_initial_data(conn):
    cur = conn.cursor()

    if not cur.execute("SELECT * FROM player WHERE id = 1").fetchone():
        cur.execute(
            """
            INSERT INTO player (id, name, xp, gold, streak_days, best_streak, completion_score, fatigue_score, last_streak_date, active_character_id)
            VALUES (1, 'Hero', 40, 0, 0, 0, 0, 0, NULL, NULL)
            """
        )

    if cur.execute("SELECT COUNT(*) c FROM identity_profiles").fetchone()["c"] == 0:
        cur.execute(
            "INSERT INTO identity_profiles (identity_name, goals) VALUES (?, ?)",
            ("Disciplined Engineer", "Engineering,Fitness,Mental Health"),
        )

    if cur.execute("SELECT COUNT(*) c FROM stats").fetchone()["c"] == 0:
        cur.executemany("INSERT INTO stats (name, value) VALUES (?, ?)", [(c, 0) for c in CATEGORIES])

    if cur.execute("SELECT COUNT(*) c FROM achievements").fetchone()["c"] == 0:
        rows = [
            ("first_quest", "First Quest", "Complete your first quest."),
            ("streak_7", "7-Day Streak", "Complete quests for 7 consecutive days."),
            ("streak_30", "30-Day Streak", "Complete quests for 30 consecutive days."),
            ("consistency_80", "Steady Flame", "Reach 80% consistency score."),
            ("engineer_path", "Engineering Mastery Path", "Complete 15 engineering quests."),
            ("recovery_wise", "Recovery Sage", "Complete 5 recovery quests."),
            ("boss_slayer", "Boss Slayer", "Complete your first Boss quest."),
        ]
        cur.executemany("INSERT INTO achievements (code, name, description) VALUES (?, ?, ?)", rows)

    if cur.execute("SELECT COUNT(*) c FROM rewards").fetchone()["c"] == 0:
        rewards = [
            ("Premium Coffee Break", "Claim a premium coffee or tea break.", 2, 50, 30),
            ("Movie Night", "Unlock a guilt-free movie night.", 3, 120, 60),
            ("Gaming Session", "Claim a bonus gaming session.", 4, 220, 100),
            ("Mini Shopping Reward", "Unlock a small purchase reward.", 5, 300, 150),
        ]
        cur.executemany(
            "INSERT INTO rewards (name, description, required_level, required_xp, gold_cost) VALUES (?, ?, ?, ?, ?)",
            rewards,
        )

    if cur.execute("SELECT COUNT(*) c FROM characters").fetchone()["c"] == 0:
        chars = [
            ("Kael Frostveil", "Mentor Mage", "static/images/characters/mentor_mage.png", "Discipline", 20, "Reach level 2", 2, 0),
            ("Rin Emberkick", "Student Fighter", "static/images/characters/student_fighter.png", "Fitness", 20, "Reach level 2", 2, 0),
            ("Nova Gridmind", "Gamer Strategist", "static/images/characters/gamer_strategist.png", "Creativity", 25, "Reach level 3", 3, 0),
            ("Pip Luckyfall", "Chaotic Adventurer", "static/images/characters/chaotic_adventurer.png", "Social", 20, "Reach level 3", 3, 0),
            ("Sora Quietblade", "Calm Swordsman", "static/images/characters/calm_swordsman.png", "Discipline", 15, "Reach level 4", 4, 0),
            ("Lumi Dawnrest", "Support Healer", "static/images/characters/healer_support_mage.png", "Mental Health", 25, "Reach level 4", 4, 0),
        ]
        cur.executemany(
            """
            INSERT INTO characters (name, role_class, avatar_path, bonus_category, bonus_percent, unlock_condition, unlock_min_level, unlocked)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            chars,
        )

    conn.commit()


def seed_ability_data(conn):
    cur = conn.cursor()
    if cur.execute("SELECT COUNT(*) c FROM abilities").fetchone()["c"] == 0:
        abilities = [
            ("flow_state", "Flow State", "Focus", "Rare", "active", "Momentum sharpens your concentration.", "After 3 quests in one day: +15% Focus XP for 2 hours.", "Focus level 10"),
            ("deep_focus", "Deep Focus", "Focus", "Common", "passive", "You are learning to remain locked in.", "Focus tasks gain bonus XP.", "30 completed quests"),
            ("momentum", "Momentum", "Discipline", "Common", "passive", "One action creates another.", "First completion gives +10% XP on next task.", "7-day streak"),
            ("iron_discipline", "Iron Discipline", "Discipline", "Epic", "passive", "You act even when motivation disappears.", "Streak penalties reduced.", "30-day streak"),
            ("second_wind", "Second Wind", "Resilience", "Rare", "passive", "When exhausted, you continue anyway.", "Missing one day does not fully reset streak.", "Consistency 70%"),
            ("unbreakable", "Unbreakable", "Resilience", "Legendary", "passive", "You recover faster than before.", "Burnout accumulation reduced by 25%.", "Best streak 45"),
            ("system_analysis", "System Analysis", "Engineering", "Rare", "passive", "Patterns become easier to recognize.", "Engineering quests gain bonus XP.", "Engineering level 15"),
            ("automation_mindset", "Automation Mindset", "Engineering", "Epic", "passive", "You seek efficient systems naturally.", "Repetitive-task fatigue reduced.", "50 completed quests"),
            ("adaptive_thinker", "Adaptive Thinker", "Creativity", "Rare", "passive", "Your mind connects unrelated ideas.", "Category-switch grants creativity bonus.", "Creativity level 10"),
            ("social_courage_trait", "Social Courage", "Social", "Common", "passive", "You are becoming more comfortable being seen.", "Social XP bonus on social quests.", "Social level 8"),
            ("calm_mind", "Calm Mind", "Recovery", "Rare", "passive", "Rest is part of growth.", "Recovery quests gain bonus XP.", "5 recovery quests"),
        ]
        cur.executemany(
            """
            INSERT INTO abilities (code, name, category, rarity, ability_type, quote, effect_text, unlock_condition)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            abilities,
        )
    if cur.execute("SELECT COUNT(*) c FROM player_abilities").fetchone()["c"] == 0:
        cur.execute(
            """
            INSERT INTO player_abilities (ability_id, unlocked, level, usage_count)
            SELECT id, 0, 1, 0 FROM abilities
            """
        )
    if cur.execute("SELECT COUNT(*) c FROM equipped_abilities").fetchone()["c"] == 0:
        cur.executemany(
            "INSERT INTO equipped_abilities (slot_type, player_ability_id) VALUES (?, NULL)",
            [("signature",), ("secondary_1",), ("secondary_2",)],
        )
    # Ensure starter abilities are usable immediately for new and existing users.
    cur.execute(
        """
        UPDATE player_abilities
        SET unlocked = 1, unlocked_at = COALESCE(unlocked_at, CURRENT_TIMESTAMP)
        WHERE ability_id IN (
          SELECT id FROM abilities WHERE code IN ('momentum', 'deep_focus', 'social_courage_trait')
        )
        """
    )
    conn.commit()


def seed_marketplace_data(conn):
    cur = conn.cursor()
    if cur.execute("SELECT COUNT(*) c FROM currencies").fetchone()["c"] == 0:
        cur.execute("INSERT INTO currencies (code, display_name, balance) VALUES ('arc_points', 'Arc Points', 0)")
    if cur.execute("SELECT COUNT(*) c FROM items").fetchone()["c"] == 0:
        items = [
            ("focus_crystal", "Focus Crystal", "Boosters", "Rare", "Temporary +10% XP for focused quests.", 60, "xp_boost", 0.10),
            ("engineer_blueprint", "Engineer's Blueprint", "Collectibles", "Epic", "A token of structured mastery.", 120, "none", 0),
            ("momentum_charm", "Momentum Charm", "Effects", "Rare", "Minor streak protection aura.", 90, "streak_boost", 1),
            ("discipline_fragment", "Discipline Fragment", "Cosmetics", "Common", "Simple badge for consistent action.", 30, "none", 0),
            ("rare_aura_shard", "Rare Aura Shard", "Cosmetics", "Legendary", "Elegant aura effect for your profile.", 240, "none", 0),
            ("bronze_frame", "Bronze Frame", "Profile Customization", "Common", "A clean bronze avatar frame.", 40, "none", 0),
            ("elite_blue_aura", "Elite Blue Aura", "Profile Customization", "Epic", "Soft blue aura theme.", 150, "none", 0),
            ("mythic_glow", "Mythic Purple Glow", "Profile Customization", "Mythic", "Minimal mythic glow accent.", 320, "none", 0),
            ("engineer_title", "Systems Apprentice", "Titles", "Rare", "A title earned through technical growth.", 100, "none", 0),
            ("night_city_wallpaper", "Night City Wallpaper", "Wallpapers", "Rare", "Subtle anime city backdrop.", 80, "none", 0),
        ]
        cur.executemany(
            """
            INSERT INTO items (code, name, category, rarity, description, price, effect_type, effect_value)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            items,
        )
    if cur.execute("SELECT COUNT(*) c FROM equipped_cosmetics").fetchone()["c"] == 0:
        cur.executemany(
            "INSERT INTO equipped_cosmetics (slot_type, item_id) VALUES (?, NULL)",
            [("frame",), ("aura",), ("title",), ("wallpaper",)],
        )
    if cur.execute("SELECT COUNT(*) c FROM marketplace_rotation").fetchone()["c"] == 0:
        rows = cur.execute("SELECT id FROM items ORDER BY id LIMIT 6").fetchall()
        for i, row in enumerate(rows):
            cur.execute(
                "INSERT INTO marketplace_rotation (item_id, featured, starts_at, ends_at) VALUES (?, ?, CURRENT_TIMESTAMP, NULL)",
                (row["id"], 1 if i < 2 else 0),
            )
    if cur.execute("SELECT COUNT(*) c FROM event_rewards").fetchone()["c"] == 0:
        cur.execute(
            """
            INSERT INTO event_rewards (event_name, item_id, currency_amount, unlock_condition, claimed)
            SELECT 'Training Arc', id, 50, 'Complete 20 quests', 0 FROM items WHERE code='engineer_title'
            """
        )
    conn.commit()


def refresh_marketplace_daily():
    """
    Refresh shop lineup each day:
    - generate one new random daily item (if not already generated today)
    - rotate marketplace featured + random stock
    """
    conn = get_db()
    today = date.today().isoformat()

    # 1) Generate one new daily random item only once per day.
    daily_code = f"daily_{today.replace('-', '')}"
    exists = conn.execute("SELECT id FROM items WHERE code = ?", (daily_code,)).fetchone()
    if not exists:
        idx = (date.today().toordinal() + datetime.now().hour) % len(DAILY_MARKET_ITEM_POOL)
        name, category, rarity, desc, price, effect_type, effect_value = DAILY_MARKET_ITEM_POOL[idx]
        conn.execute(
            """
            INSERT INTO items (code, name, category, rarity, description, price, effect_type, effect_value)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (daily_code, f"{name} [{today}]", category, rarity, desc, price, effect_type, effect_value),
        )

    # 2) If today's rotation already exists, keep it.
    has_today_rotation = conn.execute(
        "SELECT COUNT(*) c FROM marketplace_rotation WHERE substr(starts_at,1,10) = ?",
        (today,),
    ).fetchone()["c"]
    if has_today_rotation > 0:
        conn.commit()
        conn.close()
        return

    # 3) Replace rotation with a fresh random lineup.
    conn.execute("DELETE FROM marketplace_rotation")
    all_items = conn.execute("SELECT id FROM items ORDER BY RANDOM() LIMIT 10").fetchall()
    for i, row in enumerate(all_items):
        conn.execute(
            """
            INSERT INTO marketplace_rotation (item_id, featured, starts_at, ends_at)
            VALUES (?, ?, CURRENT_TIMESTAMP, NULL)
            """,
            (row["id"], 1 if i < 3 else 0),
        )
    conn.commit()
    conn.close()


def get_player():
    conn = get_db()
    row = conn.execute("SELECT * FROM player WHERE id = 1").fetchone()
    conn.close()
    return dict(row)


def update_player_xp(new_xp):
    conn = get_db()
    conn.execute("UPDATE player SET xp = ? WHERE id = 1", (new_xp,))
    conn.commit()
    conn.close()


def update_player_gold(new_gold):
    conn = get_db()
    conn.execute("UPDATE player SET gold = ? WHERE id = 1", (new_gold,))
    conn.commit()
    conn.close()


def update_profile_image(path_or_none, avatar_type="custom"):
    conn = get_db()
    conn.execute(
        """
        UPDATE player
        SET profile_image_path = ?, avatar_type = ?, avatar_last_updated = CURRENT_TIMESTAMP
        WHERE id = 1
        """,
        (path_or_none, avatar_type),
    )
    conn.commit()
    conn.close()


def update_player_name(name):
    conn = get_db()
    conn.execute("UPDATE player SET name = ? WHERE id = 1", (name,))
    conn.commit()
    conn.close()


def update_player_preferences(theme_mode, sound_enabled):
    conn = get_db()
    conn.execute(
        "UPDATE player SET theme_mode = ?, sound_enabled = ? WHERE id = 1",
        (theme_mode, 1 if sound_enabled else 0),
    )
    conn.commit()
    conn.close()


def complete_onboarding():
    conn = get_db()
    conn.execute("UPDATE player SET onboarding_completed = 1 WHERE id = 1")
    conn.commit()
    conn.close()


def update_streak(streak_days, last_date):
    conn = get_db()
    current = conn.execute("SELECT best_streak FROM player WHERE id = 1").fetchone()["best_streak"]
    best = max(current, streak_days)
    conn.execute(
        "UPDATE player SET streak_days = ?, best_streak = ?, last_streak_date = ? WHERE id = 1",
        (streak_days, best, last_date.isoformat()),
    )
    conn.commit()
    conn.close()


def update_completion_score(score):
    conn = get_db()
    conn.execute("UPDATE player SET completion_score = ? WHERE id = 1", (score,))
    conn.commit()
    conn.close()


def update_fatigue(new_fatigue):
    conn = get_db()
    conn.execute("UPDATE player SET fatigue_score = ? WHERE id = 1", (max(0, min(100, new_fatigue)),))
    conn.commit()
    conn.close()


def get_identity_profile():
    conn = get_db()
    row = conn.execute("SELECT * FROM identity_profiles ORDER BY id DESC LIMIT 1").fetchone()
    conn.close()
    return dict(row) if row else {"identity_name": "Disciplined Engineer", "goals": "Engineering"}


def update_identity_profile(identity_name, goals_csv):
    conn = get_db()
    existing = conn.execute("SELECT id FROM identity_profiles ORDER BY id DESC LIMIT 1").fetchone()
    if existing:
        conn.execute(
            "UPDATE identity_profiles SET identity_name = ?, goals = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (identity_name, goals_csv, existing["id"]),
        )
    else:
        conn.execute("INSERT INTO identity_profiles (identity_name, goals) VALUES (?, ?)", (identity_name, goals_csv))
    conn.commit()
    conn.close()


def get_all_stats():
    conn = get_db()
    rows = conn.execute("SELECT * FROM stats ORDER BY name").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_stat(name):
    conn = get_db()
    row = conn.execute("SELECT * FROM stats WHERE name = ?", (name,)).fetchone()
    conn.close()
    return dict(row) if row else None


def update_stat(name, val):
    conn = get_db()
    conn.execute("UPDATE stats SET value = ? WHERE name = ?", (val, name))
    conn.commit()
    conn.close()


def create_quest(title, description, category, difficulty, recurrence, due_date, source="manual"):
    xp = DIFFICULTY_XP.get(difficulty, 25)
    gold = DIFFICULTY_GOLD.get(difficulty, 12)
    conn = get_db()
    has_type = table_has_column(conn, "quests", "type")
    if has_type:
        conn.execute(
            """
            INSERT INTO quests (title, description, category, difficulty, xp_reward, gold_reward, recurrence, type, quest_source, due_date, status, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'pending', CURRENT_TIMESTAMP)
            """,
            (title, description, category, difficulty, xp, gold, recurrence, recurrence, source, due_date),
        )
    else:
        conn.execute(
            """
            INSERT INTO quests (title, description, category, difficulty, xp_reward, gold_reward, recurrence, quest_source, due_date, status, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'pending', CURRENT_TIMESTAMP)
            """,
            (title, description, category, difficulty, xp, gold, recurrence, source, due_date),
        )
    conn.commit()
    conn.close()


def get_quests(category_filter=None, difficulty_filter=None, sort_by="due_date"):
    conn = get_db()
    q = "SELECT * FROM quests"
    filters = []
    params = []
    if category_filter and category_filter != "All":
        filters.append("category = ?")
        params.append(category_filter)
    if difficulty_filter and difficulty_filter != "All":
        filters.append("difficulty = ?")
        params.append(difficulty_filter)
    if filters:
        q += " WHERE " + " AND ".join(filters)
    if sort_by == "xp":
        q += " ORDER BY xp_reward DESC, id DESC"
    else:
        q += " ORDER BY COALESCE(due_date, '9999-12-31') ASC, id DESC"
    rows = conn.execute(q, tuple(params)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_quest(quest_id):
    conn = get_db()
    row = conn.execute("SELECT * FROM quests WHERE id = ?", (quest_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def complete_quest_record(quest_id):
    conn = get_db()
    now = datetime.now().isoformat(timespec="seconds")
    conn.execute("UPDATE quests SET status = 'completed', completed_at = ? WHERE id = ?", (now, quest_id))
    conn.commit()
    conn.close()


def get_daily_missions():
    return [q for q in get_quests() if q["recurrence"] == "daily" and q["status"] == "pending"]


def get_main_quests():
    return [q for q in get_quests() if q["difficulty"] in ("Hard", "Boss") and q["status"] == "pending"]


def get_boss_fights():
    return [q for q in get_quests() if q["difficulty"] == "Boss" and q["status"] == "pending"]


def get_completed_today_count():
    today = date.today().isoformat()
    conn = get_db()
    row = conn.execute("SELECT COUNT(*) c FROM quests WHERE status='completed' AND substr(completed_at,1,10)=?", (today,)).fetchone()
    conn.close()
    return row["c"] if row else 0


def get_completion_metrics(days=14):
    since = (date.today() - timedelta(days=days)).isoformat()
    conn = get_db()
    total = conn.execute("SELECT COUNT(*) c FROM quests WHERE due_date >= ?", (since,)).fetchone()["c"]
    done = conn.execute("SELECT COUNT(*) c FROM quests WHERE status='completed' AND due_date >= ?", (since,)).fetchone()["c"]
    conn.close()
    pct = int((done / total) * 100) if total else 0
    return {"total": total, "done": done, "pct": pct}


def insert_habit_history(quest):
    conn = get_db()
    intensity = {"Easy": 1, "Medium": 2, "Hard": 3, "Boss": 4}.get(quest["difficulty"], 1)
    duration = {"Easy": 5, "Medium": 10, "Hard": 20, "Boss": 45}.get(quest["difficulty"], 5)
    conn.execute(
        """
        INSERT INTO habit_history (quest_id, category, difficulty, was_completed, completed_on, duration_hint_minutes, intensity)
        VALUES (?, ?, ?, 1, ?, ?, ?)
        """,
        (quest["id"], quest["category"], quest["difficulty"], date.today().isoformat(), duration, intensity),
    )
    conn.commit()
    conn.close()


def get_achievements():
    conn = get_db()
    rows = conn.execute("SELECT * FROM achievements ORDER BY id").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def unlock_achievement(code):
    conn = get_db()
    conn.execute("UPDATE achievements SET unlocked=1, unlocked_at=CURRENT_TIMESTAMP WHERE code=?", (code,))
    conn.commit()
    conn.close()


def get_engineering_completion_count():
    conn = get_db()
    row = conn.execute("SELECT COUNT(*) c FROM habit_history WHERE category='Engineering' AND was_completed=1").fetchone()
    conn.close()
    return row["c"]


def get_recovery_completion_count():
    conn = get_db()
    row = conn.execute(
        "SELECT COUNT(*) c FROM quests WHERE status='completed' AND (category='Mental Health' OR title LIKE '%recovery%' OR title LIKE '%Sleep%')"
    ).fetchone()
    conn.close()
    return row["c"]


def has_completed_boss():
    conn = get_db()
    row = conn.execute("SELECT COUNT(*) c FROM quests WHERE status='completed' AND difficulty='Boss'").fetchone()
    conn.close()
    return row["c"] > 0


def update_achievements(player):
    metrics = get_completion_metrics(14)
    if get_total_completed_quests() >= 1:
        unlock_achievement("first_quest")
    if player["streak_days"] >= 7:
        unlock_achievement("streak_7")
    if player["streak_days"] >= 30:
        unlock_achievement("streak_30")
    if metrics["pct"] >= 80:
        unlock_achievement("consistency_80")
    if get_engineering_completion_count() >= 15:
        unlock_achievement("engineer_path")
    if get_recovery_completion_count() >= 5:
        unlock_achievement("recovery_wise")
    if has_completed_boss():
        unlock_achievement("boss_slayer")


def get_total_completed_quests():
    conn = get_db()
    row = conn.execute("SELECT COUNT(*) c FROM quests WHERE status='completed'").fetchone()
    conn.close()
    return row["c"]


def get_rewards():
    conn = get_db()
    rows = conn.execute("SELECT * FROM rewards ORDER BY id").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_reward(reward_id):
    conn = get_db()
    row = conn.execute("SELECT * FROM rewards WHERE id = ?", (reward_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def create_reward(name, description, required_level, required_xp, gold_cost):
    conn = get_db()
    conn.execute(
        "INSERT INTO rewards (name, description, required_level, required_xp, gold_cost) VALUES (?, ?, ?, ?, ?)",
        (name, description, required_level, required_xp, gold_cost),
    )
    conn.commit()
    conn.close()


def claim_reward(reward_id):
    conn = get_db()
    conn.execute("UPDATE rewards SET claimed=1, claimed_at=CURRENT_TIMESTAMP WHERE id=?", (reward_id,))
    conn.commit()
    conn.close()


def get_characters():
    conn = get_db()
    rows = conn.execute("SELECT * FROM characters ORDER BY id").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_character(character_id):
    conn = get_db()
    row = conn.execute("SELECT * FROM characters WHERE id=?", (character_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def select_active_character(character_id):
    conn = get_db()
    conn.execute("UPDATE player SET active_character_id = ? WHERE id = 1", (character_id,))
    conn.commit()
    conn.close()


def unlock_characters_for_level(level):
    conn = get_db()
    conn.execute("UPDATE characters SET unlocked = 1 WHERE unlock_min_level <= ?", (level,))
    conn.commit()
    conn.close()


def get_recent_titles(limit=30):
    conn = get_db()
    rows = conn.execute("SELECT title FROM quests ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    conn.close()
    return {r["title"] for r in rows}


def get_most_ignored_categories(days=14):
    since = (date.today() - timedelta(days=days)).isoformat()
    conn = get_db()
    rows = conn.execute(
        """
        SELECT category,
               SUM(CASE WHEN status='completed' THEN 1 ELSE 0 END) done,
               COUNT(*) total
        FROM quests
        WHERE due_date >= ?
        GROUP BY category
        """,
        (since,),
    ).fetchall()
    conn.close()
    scored = []
    for r in rows:
        total = r["total"] or 1
        done = r["done"] or 0
        ratio = done / total
        scored.append((ratio, r["category"]))
    scored.sort(key=lambda x: x[0])
    return [c for _, c in scored[:3]]


def _pick_from_pool(category, fatigue_score):
    if fatigue_score >= 65:
        return MENTAL_POOL
    if category == "Engineering":
        return ENGINEERING_POOL
    if category == "Fitness":
        return FITNESS_POOL
    if category == "Mental Health":
        return MENTAL_POOL
    return GENERAL_POOL.get(category, ["Do one tiny action for this category"])


def _difficulty_from_consistency(score):
    if score < 45:
        return "Easy"
    if score < 70:
        return "Medium"
    if score < 88:
        return "Hard"
    return "Boss"


def should_generate_daily(today_str):
    conn = get_db()
    row = conn.execute("SELECT COUNT(*) c FROM generation_log WHERE generated_date = ?", (today_str,)).fetchone()
    conn.close()
    return row["c"] == 0


def should_generate_weekly(week_key):
    conn = get_db()
    row = conn.execute("SELECT COUNT(*) c FROM generation_log WHERE week_key = ?", (week_key,)).fetchone()
    conn.close()
    return row["c"] == 0


def should_generate_monthly(month_key):
    conn = get_db()
    row = conn.execute("SELECT COUNT(*) c FROM generation_log WHERE month_key = ?", (month_key,)).fetchone()
    conn.close()
    return row["c"] == 0


def mark_generation(today_str, week_key, month_key, did_daily, did_weekly, did_monthly):
    conn = get_db()
    conn.execute(
        "INSERT INTO generation_log (generated_date, week_key, month_key) VALUES (?, ?, ?)",
        (today_str if did_daily else None, week_key if did_weekly else None, month_key if did_monthly else None),
    )
    conn.commit()
    conn.close()


def auto_generate_quests(player_level):
    today = date.today()
    today_str = today.isoformat()
    week_key = f"{today.isocalendar().year}-W{today.isocalendar().week}"
    month_key = today.strftime("%Y-%m")

    did_daily = should_generate_daily(today_str)
    did_weekly = today.weekday() == 0 and should_generate_weekly(week_key)
    did_monthly = today.day == 1 and should_generate_monthly(month_key)

    if not (did_daily or did_weekly or did_monthly):
        return []

    profile = get_identity_profile()
    goals = [g.strip() for g in profile.get("goals", "Engineering").split(",") if g.strip()]
    goals = [g for g in goals if g in CATEGORIES] or ["Engineering"]

    player = get_player()
    fatigue = player.get("fatigue_score", 0)
    completion_score = player.get("completion_score", 0)
    ignored = get_most_ignored_categories(14)
    priorities = goals + [c for c in ignored if c not in goals]

    # If burnout signs are high, prioritize recovery and easier quests.
    if fatigue >= 65 and "Mental Health" not in priorities:
        priorities.insert(0, "Mental Health")

    recent_titles = get_recent_titles(30)
    generated = []

    def add_generated(category, recurrence, due, base_diff=None):
        pool = _pick_from_pool(category, fatigue)
        idx = (len(recent_titles) + len(generated) + player_level) % len(pool)
        title = pool[idx]
        if title in recent_titles:
            idx = (idx + 1) % len(pool)
            title = pool[idx]
        difficulty = base_diff or _difficulty_from_consistency(completion_score)
        if fatigue >= 65 and difficulty in ("Hard", "Boss"):
            difficulty = "Easy"
        desc = "Atomic Habit Arc: tiny consistent action that reinforces your identity."
        create_quest(title, desc, category, difficulty, recurrence, due, source="auto")
        generated.append(title)

    if did_daily:
        daily_cats = priorities[:4]
        for c in daily_cats:
            add_generated(c, "daily", today_str)
        # Habit stacking suggestion as actionable quest
        create_quest(
            "Habit Stack: After brushing teeth, breathe for 1 minute",
            "Make It Obvious + Easy: attach a tiny habit to an existing routine.",
            "Mental Health",
            "Easy",
            "daily",
            today_str,
            source="auto",
        )
        generated.append("Habit Stack: After brushing teeth, breathe for 1 minute")

    if did_weekly:
        next_week = (today + timedelta(days=6)).isoformat()
        for c in priorities[:3]:
            add_generated(c, "weekly", next_week, base_diff="Medium")
        create_quest(
            "Weekly Milestone: Review wins and adjust next week plan",
            "Make It Satisfying: celebrate consistency and plan one tiny upgrade.",
            "Discipline",
            "Medium",
            "weekly",
            next_week,
            source="auto",
        )
        generated.append("Weekly Milestone: Review wins and adjust next week plan")

    if did_monthly:
        end_month = (today + timedelta(days=30)).isoformat()
        create_quest(
            f"Monthly Milestone: {profile['identity_name']} evolution checkpoint",
            "Identity-based progress review and next micro-habit upgrade.",
            priorities[0],
            "Hard",
            "monthly",
            end_month,
            source="auto",
        )
        generated.append(f"Monthly Milestone: {profile['identity_name']} evolution checkpoint")

    mark_generation(today_str, week_key, month_key, did_daily, did_weekly, did_monthly)
    return generated


def refresh_recurring_quests():
    conn = get_db()
    today = date.today()
    rows = conn.execute("SELECT * FROM quests WHERE status='completed' AND recurrence IN ('daily','weekly')").fetchall()
    for r in rows:
        if not r["completed_at"]:
            continue
        day = datetime.fromisoformat(r["completed_at"]).date()
        reset = False
        if r["recurrence"] == "daily" and day < today:
            reset = True
        if r["recurrence"] == "weekly" and today - day >= timedelta(days=7):
            reset = True
        if reset:
            conn.execute("UPDATE quests SET status='pending', completed_at=NULL WHERE id=?", (r["id"],))
    conn.commit()
    conn.close()


def get_rewards_summary_message():
    player = get_player()
    return ANIME_MESSAGES[(player["xp"] + player["streak_days"]) % len(ANIME_MESSAGES)]


# -------------------------
# Ability System
# -------------------------
def get_abilities():
    conn = get_db()
    rows = conn.execute(
        """
        SELECT a.*, pa.id AS player_ability_id, pa.unlocked, pa.level, pa.usage_count
        FROM abilities a
        JOIN player_abilities pa ON pa.ability_id = a.id
        ORDER BY
          CASE a.rarity WHEN 'Legendary' THEN 4 WHEN 'Epic' THEN 3 WHEN 'Rare' THEN 2 ELSE 1 END DESC,
          a.name
        """
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_equipped_abilities():
    conn = get_db()
    rows = conn.execute(
        """
        SELECT ea.slot_type, pa.id AS player_ability_id, a.code, a.name, a.category, a.rarity, a.ability_type, pa.level
        FROM equipped_abilities ea
        LEFT JOIN player_abilities pa ON pa.id = ea.player_ability_id
        LEFT JOIN abilities a ON a.id = pa.ability_id
        ORDER BY ea.id
        """
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def equip_ability(slot_type, player_ability_id):
    conn = get_db()
    unlocked = conn.execute("SELECT unlocked FROM player_abilities WHERE id = ?", (player_ability_id,)).fetchone()
    if not unlocked or unlocked["unlocked"] == 0:
        conn.close()
        return False
    conn.execute("UPDATE equipped_abilities SET player_ability_id = ? WHERE slot_type = ?", (player_ability_id, slot_type))
    conn.commit()
    conn.close()
    return True


def activate_ability(code):
    conn = get_db()
    pa = conn.execute(
        """
        SELECT pa.id
        FROM player_abilities pa
        JOIN abilities a ON a.id = pa.ability_id
        WHERE a.code = ? AND pa.unlocked = 1
        """,
        (code,),
    ).fetchone()
    if not pa:
        conn.close()
        return False
    available = conn.execute("SELECT available_at FROM cooldowns WHERE ability_code = ?", (code,)).fetchone()
    now = datetime.now()
    if available and available["available_at"]:
        if datetime.fromisoformat(available["available_at"]) > now:
            conn.close()
            return False
    # 2-hour active window via cooldown end timestamp
    ends_at = (now + timedelta(hours=2)).isoformat(timespec="seconds")
    conn.execute(
        "INSERT INTO cooldowns (ability_code, available_at) VALUES (?, ?) ON CONFLICT(ability_code) DO UPDATE SET available_at=excluded.available_at",
        (code, ends_at),
    )
    conn.execute(
        "INSERT INTO ability_usage_history (player_ability_id, event_type, value_delta) VALUES (?, 'activation', 1)",
        (pa["id"],),
    )
    conn.commit()
    conn.close()
    return True


def get_active_boost(code):
    conn = get_db()
    row = conn.execute("SELECT available_at FROM cooldowns WHERE ability_code = ?", (code,)).fetchone()
    conn.close()
    if not row or not row["available_at"]:
        return False
    return datetime.fromisoformat(row["available_at"]) > datetime.now()


def register_ability_usage(code, event_type, delta=1):
    conn = get_db()
    pa = conn.execute(
        """
        SELECT pa.id, pa.level, pa.usage_count
        FROM player_abilities pa
        JOIN abilities a ON a.id = pa.ability_id
        WHERE a.code = ?
        """,
        (code,),
    ).fetchone()
    if not pa:
        conn.close()
        return
    new_usage = pa["usage_count"] + 1
    new_level = min(5, 1 + (new_usage // 10))
    conn.execute("UPDATE player_abilities SET usage_count = ?, level = ? WHERE id = ?", (new_usage, new_level, pa["id"]))
    conn.execute(
        "INSERT INTO ability_usage_history (player_ability_id, event_type, value_delta) VALUES (?, ?, ?)",
        (pa["id"], event_type, delta),
    )
    conn.commit()
    conn.close()


def evaluate_ability_unlocks():
    player = get_player()
    stats = {s["name"]: s["value"] for s in get_all_stats()}
    metrics = get_completion_metrics(30)
    completed = get_total_completed_quests()
    recovery = get_recovery_completion_count()
    to_unlock = []
    if player["streak_days"] >= 7:
        to_unlock.append("momentum")
    if completed >= 30:
        to_unlock.append("deep_focus")
    if player["streak_days"] >= 30:
        to_unlock.append("iron_discipline")
    if metrics["pct"] >= 70:
        to_unlock.append("second_wind")
    if player["best_streak"] >= 45:
        to_unlock.append("unbreakable")
    if stats.get("Engineering", 0) >= 150:
        to_unlock.append("system_analysis")
    if completed >= 50:
        to_unlock.append("automation_mindset")
    if stats.get("Creativity", 0) >= 100:
        to_unlock.append("adaptive_thinker")
    if stats.get("Social", 0) >= 80:
        to_unlock.append("social_courage_trait")
    if recovery >= 5:
        to_unlock.append("calm_mind")
    if stats.get("Discipline", 0) >= 100:
        to_unlock.append("flow_state")
    if not to_unlock:
        return []
    conn = get_db()
    unlocked_names = []
    for code in to_unlock:
        row = conn.execute(
            """
            SELECT pa.id, pa.unlocked, a.name
            FROM player_abilities pa
            JOIN abilities a ON a.id = pa.ability_id
            WHERE a.code = ?
            """,
            (code,),
        ).fetchone()
        if row and row["unlocked"] == 0:
            conn.execute("UPDATE player_abilities SET unlocked = 1, unlocked_at = CURRENT_TIMESTAMP WHERE id = ?", (row["id"],))
            unlocked_names.append(row["name"])
    conn.commit()
    conn.close()
    return unlocked_names


def get_ability_effects():
    equipped = get_equipped_abilities()
    effects = {
        "xp_bonus_pct": 0.0,
        "streak_protect": False,
        "burnout_reduction_pct": 0.0,
        "recovery_bonus_pct": 0.0,
        "engineering_bonus_pct": 0.0,
        "social_bonus_pct": 0.0,
        "focus_bonus_pct": 0.0,
        "momentum_next_task": False,
    }
    for e in equipped:
        if not e.get("code"):
            continue
        code = e["code"]
        lv = e.get("level") or 1
        if code == "momentum":
            effects["momentum_next_task"] = True
        elif code == "iron_discipline":
            effects["streak_protect"] = True
        elif code == "unbreakable":
            effects["burnout_reduction_pct"] += 0.25
        elif code == "system_analysis":
            effects["engineering_bonus_pct"] += (0.08 + lv * 0.01)
        elif code == "social_courage_trait":
            effects["social_bonus_pct"] += (0.07 + lv * 0.01)
        elif code == "calm_mind":
            effects["recovery_bonus_pct"] += (0.10 + lv * 0.02)
        elif code == "deep_focus":
            effects["focus_bonus_pct"] += (0.08 + lv * 0.01)
        elif code == "flow_state" and get_active_boost("flow_state"):
            effects["focus_bonus_pct"] += (0.12 + lv * 0.015)
    return effects


# -------------------------
# Marketplace / Inventory
# -------------------------
def get_currency():
    conn = get_db()
    row = conn.execute("SELECT * FROM currencies WHERE code='arc_points'").fetchone()
    conn.close()
    return dict(row) if row else {"display_name": "Arc Points", "balance": 0}


def add_currency(amount):
    conn = get_db()
    conn.execute("UPDATE currencies SET balance = balance + ? WHERE code='arc_points'", (max(0, int(amount)),))
    conn.commit()
    conn.close()


def spend_currency(amount):
    amount = max(0, int(amount))
    conn = get_db()
    row = conn.execute("SELECT balance FROM currencies WHERE code='arc_points'").fetchone()
    if not row or row["balance"] < amount:
        conn.close()
        return False
    conn.execute("UPDATE currencies SET balance = balance - ? WHERE code='arc_points'", (amount,))
    conn.commit()
    conn.close()
    return True


def get_marketplace_items():
    conn = get_db()
    rows = conn.execute(
        """
        SELECT i.*, mr.featured
        FROM marketplace_rotation mr
        JOIN items i ON i.id = mr.item_id
        ORDER BY mr.featured DESC, i.rarity DESC, i.name
        """
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_item(item_id):
    conn = get_db()
    row = conn.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def add_to_inventory(item_id, qty=1):
    conn = get_db()
    row = conn.execute("SELECT id, quantity FROM inventory WHERE item_id = ?", (item_id,)).fetchone()
    if row:
        conn.execute("UPDATE inventory SET quantity = quantity + ? WHERE id = ?", (qty, row["id"]))
    else:
        conn.execute("INSERT INTO inventory (item_id, quantity) VALUES (?, ?)", (item_id, qty))
    conn.commit()
    conn.close()


def get_inventory_items():
    conn = get_db()
    rows = conn.execute(
        """
        SELECT inv.id AS inventory_id, inv.item_id, inv.quantity, inv.acquired_at, i.*
        FROM inventory inv
        JOIN items i ON i.id = inv.item_id
        ORDER BY inv.acquired_at DESC
        """
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def purchase_item(item_id):
    item = get_item(item_id)
    if not item:
        return False, "Item not found."
    if not spend_currency(item["price"]):
        return False, "Not enough currency."
    add_to_inventory(item_id, 1)
    conn = get_db()
    conn.execute("INSERT INTO loot_drops (item_id, source) VALUES (?, 'marketplace_purchase')", (item_id,))
    conn.commit()
    conn.close()
    return True, f"{item['name']} added to inventory."


def equip_cosmetic(slot_type, item_id):
    if slot_type not in ("frame", "aura", "title", "wallpaper"):
        return False
    conn = get_db()
    owned = conn.execute("SELECT quantity FROM inventory WHERE item_id = ? AND quantity > 0", (item_id,)).fetchone()
    if not owned:
        conn.close()
        return False
    conn.execute("UPDATE equipped_cosmetics SET item_id = ? WHERE slot_type = ?", (item_id, slot_type))
    conn.commit()
    conn.close()
    return True


def get_equipped_cosmetics():
    conn = get_db()
    rows = conn.execute(
        """
        SELECT ec.slot_type, ec.item_id, i.name, i.rarity, i.category
        FROM equipped_cosmetics ec
        LEFT JOIN items i ON i.id = ec.item_id
        ORDER BY ec.id
        """
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def claim_daily_reward():
    today = date.today().isoformat()
    conn = get_db()
    row = conn.execute("SELECT * FROM daily_rewards WHERE reward_date = ?", (today,)).fetchone()
    if row and row["claimed"] == 1:
        conn.close()
        return False, "Already claimed today."
    if not row:
        amount = 20
        conn.execute("INSERT INTO daily_rewards (reward_date, amount, claimed) VALUES (?, ?, 0)", (today, amount))
        row = conn.execute("SELECT * FROM daily_rewards WHERE reward_date = ?", (today,)).fetchone()
    conn.execute("UPDATE daily_rewards SET claimed = 1 WHERE id = ?", (row["id"],))
    conn.commit()
    conn.close()
    add_currency(row["amount"])
    return True, f"+{row['amount']} Arc Points claimed."


def maybe_drop_loot(source="quest_completion"):
    conn = get_db()
    item = conn.execute(
        """
        SELECT id, name FROM items
        WHERE rarity IN ('Common','Rare','Epic')
        ORDER BY RANDOM() LIMIT 1
        """
    ).fetchone()
    if not item:
        conn.close()
        return None
    # deterministic low-frequency drop based on timestamp seconds
    should = datetime.now().second % 5 == 0
    if should:
        conn.execute("INSERT INTO loot_drops (item_id, source) VALUES (?, ?)", (item["id"], source))
        row = conn.execute("SELECT id, quantity FROM inventory WHERE item_id = ?", (item["id"],)).fetchone()
        if row:
            conn.execute("UPDATE inventory SET quantity = quantity + 1 WHERE id = ?", (row["id"],))
        else:
            conn.execute("INSERT INTO inventory (item_id, quantity) VALUES (?, 1)", (item["id"],))
        conn.commit()
        conn.close()
        return dict(item)
    conn.close()
    return None

# -------------------------
# Extended Schedule / Auth / Day Monitoring / Bad Habit System
# -------------------------
def init_extended_db():
    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            username TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS schedule_settings (
            id INTEGER PRIMARY KEY,
            user_id INTEGER NOT NULL,
            timezone TEXT NOT NULL DEFAULT 'Asia/Manila',
            work_days_json TEXT NOT NULL DEFAULT '["Mon","Tue","Wed","Thu","Fri"]',
            work_start TEXT NOT NULL DEFAULT '08:00',
            work_end TEXT NOT NULL DEFAULT '17:00',
            lunch_start TEXT NOT NULL DEFAULT '12:00',
            lunch_end TEXT NOT NULL DEFAULT '13:00',
            sleep_target TEXT NOT NULL DEFAULT '23:00',
            reminder_times_json TEXT NOT NULL DEFAULT '["07:20","12:10","17:30","21:30"]'
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS notification_settings (
            id INTEGER PRIMARY KEY,
            user_id INTEGER NOT NULL,
            browser_enabled INTEGER NOT NULL DEFAULT 0,
            in_app_enabled INTEGER NOT NULL DEFAULT 1,
            quiet_hours_start TEXT NOT NULL DEFAULT '08:00',
            quiet_hours_end TEXT NOT NULL DEFAULT '17:00',
            streak_reminder_enabled INTEGER NOT NULL DEFAULT 1
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS bad_habits (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL UNIQUE,
            category TEXT NOT NULL,
            default_replacement TEXT NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS bad_habit_logs (
            id INTEGER PRIMARY KEY,
            user_id INTEGER NOT NULL,
            bad_habit_id INTEGER NOT NULL,
            severity TEXT NOT NULL,
            trigger_text TEXT,
            time_of_day TEXT,
            reflection TEXT,
            replacement_action TEXT,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS penalties (
            id INTEGER PRIMARY KEY,
            log_id INTEGER NOT NULL,
            xp_delta INTEGER NOT NULL DEFAULT 0,
            fatigue_delta INTEGER NOT NULL DEFAULT 0,
            loot_modifier REAL NOT NULL DEFAULT 0,
            reward_delay_hours INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS active_debuffs (
            id INTEGER PRIMARY KEY,
            user_id INTEGER NOT NULL,
            debuff_name TEXT NOT NULL,
            effect_text TEXT NOT NULL,
            expires_at TEXT,
            active INTEGER NOT NULL DEFAULT 1
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS recovery_quests (
            id INTEGER PRIMARY KEY,
            user_id INTEGER NOT NULL,
            source_log_id INTEGER,
            title TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'pending',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS work_notes (
            id INTEGER PRIMARY KEY,
            user_id INTEGER NOT NULL,
            note TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    """)

    if cur.execute("SELECT COUNT(*) c FROM bad_habits").fetchone()["c"] == 0:
        rows = [
            ("Doomscrolling", "Distraction", "5-minute walk"),
            ("Skipped Sleep Target", "Recovery", "Sleep 30 minutes earlier tonight"),
            ("Missed Workout", "Fitness", "2-minute movement reset"),
            ("Procrastinated Work", "Work", "Start one 2-minute task"),
            ("Overspending", "Finance", "Log one expense"),
            ("Skipped Study Session", "Learning", "Open study material for 2 minutes"),
            ("Excessive Gaming", "Distraction", "Phone away for 20 minutes"),
            ("Too Much Junk Food", "Health", "Drink water and eat one fruit"),
            ("Avoided Communication", "Social", "Send one simple check-in message"),
        ]
        cur.executemany("INSERT INTO bad_habits (name, category, default_replacement) VALUES (?, ?, ?)", rows)

    conn.commit()
    conn.close()


def get_or_create_user(username, password_hash):
    conn = get_db()
    row = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
    if row:
        conn.close()
        return dict(row), False
    conn.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)", (username, password_hash))
    conn.commit()
    row = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
    conn.close()
    return dict(row), True


def get_user_by_username(username):
    conn = get_db()
    row = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
    conn.close()
    return dict(row) if row else None


def ensure_user_settings(user_id):
    conn = get_db()
    s = conn.execute("SELECT id FROM schedule_settings WHERE user_id = ?", (user_id,)).fetchone()
    if not s:
        conn.execute("INSERT INTO schedule_settings (user_id) VALUES (?)", (user_id,))
    n = conn.execute("SELECT id FROM notification_settings WHERE user_id = ?", (user_id,)).fetchone()
    if not n:
        conn.execute("INSERT INTO notification_settings (user_id) VALUES (?)", (user_id,))
    conn.commit()
    conn.close()


def get_schedule_settings(user_id):
    conn = get_db()
    row = conn.execute("SELECT * FROM schedule_settings WHERE user_id = ?", (user_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def update_schedule_settings(user_id, payload):
    conn = get_db()
    conn.execute(
        """
        UPDATE schedule_settings
        SET timezone=?, work_days_json=?, work_start=?, work_end=?, lunch_start=?, lunch_end=?, sleep_target=?, reminder_times_json=?
        WHERE user_id=?
        """,
        (
            payload["timezone"], payload["work_days_json"], payload["work_start"], payload["work_end"],
            payload["lunch_start"], payload["lunch_end"], payload["sleep_target"], payload["reminder_times_json"], user_id
        ),
    )
    conn.commit()
    conn.close()


def get_notification_settings(user_id):
    conn = get_db()
    row = conn.execute("SELECT * FROM notification_settings WHERE user_id = ?", (user_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def update_notification_settings(user_id, payload):
    conn = get_db()
    conn.execute(
        """
        UPDATE notification_settings
        SET browser_enabled=?, in_app_enabled=?, quiet_hours_start=?, quiet_hours_end=?, streak_reminder_enabled=?
        WHERE user_id=?
        """,
        (
            payload["browser_enabled"], payload["in_app_enabled"], payload["quiet_hours_start"], payload["quiet_hours_end"], payload["streak_reminder_enabled"], user_id
        ),
    )
    conn.commit()
    conn.close()


def get_day_phase(user_id):
    s = get_schedule_settings(user_id)
    now = datetime.now().time()
    work_start = datetime.strptime(s["work_start"], "%H:%M").time()
    work_end = datetime.strptime(s["work_end"], "%H:%M").time()
    lunch_start = datetime.strptime(s["lunch_start"], "%H:%M").time()
    lunch_end = datetime.strptime(s["lunch_end"], "%H:%M").time()
    sleep_target = datetime.strptime(s["sleep_target"], "%H:%M").time()

    if now < work_start:
        return "Morning Preparation"
    if lunch_start <= now <= lunch_end:
        return "Lunch / Recovery"
    if work_start <= now <= work_end:
        return "Work Mode"
    if now < sleep_target:
        return "After Work"
    return "Night Reset"


def create_work_note(user_id, note):
    conn = get_db()
    conn.execute("INSERT INTO work_notes (user_id, note) VALUES (?, ?)", (user_id, note))
    conn.commit()
    conn.close()


def get_recent_work_notes(user_id, limit=8):
    conn = get_db()
    rows = conn.execute("SELECT * FROM work_notes WHERE user_id = ? ORDER BY id DESC LIMIT ?", (user_id, limit)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_bad_habits():
    conn = get_db()
    rows = conn.execute("SELECT * FROM bad_habits ORDER BY name").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def log_bad_habit(user_id, bad_habit_id, severity, trigger_text, time_of_day, reflection, replacement_action):
    conn = get_db()
    conn.execute(
        """
        INSERT INTO bad_habit_logs (user_id, bad_habit_id, severity, trigger_text, time_of_day, reflection, replacement_action)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (user_id, bad_habit_id, severity, trigger_text, time_of_day, reflection, replacement_action),
    )
    log_id = conn.execute("SELECT last_insert_rowid() id").fetchone()["id"]

    xp_delta = -5 if severity == "Low" else -12 if severity == "Medium" else -20
    fatigue_delta = 2 if severity == "Low" else 5 if severity == "Medium" else 8
    loot_mod = -0.02 if severity == "Low" else -0.05 if severity == "Medium" else -0.08

    conn.execute(
        "INSERT INTO penalties (log_id, xp_delta, fatigue_delta, loot_modifier, reward_delay_hours) VALUES (?, ?, ?, ?, ?)",
        (log_id, xp_delta, fatigue_delta, loot_mod, 0),
    )

    debuff_name = "Distracted" if "scroll" in (trigger_text or "").lower() else "Low Energy" if severity != "Low" else "Avoidance"
    effect_text = "Reduced Focus XP for next quest" if debuff_name == "Distracted" else "Increased fatigue until recovery" if debuff_name == "Low Energy" else "Main quest reward reduced until one step done"
    expires = (datetime.now() + timedelta(hours=6)).isoformat(timespec="seconds")
    conn.execute(
        "INSERT INTO active_debuffs (user_id, debuff_name, effect_text, expires_at, active) VALUES (?, ?, ?, ?, 1)",
        (user_id, debuff_name, effect_text, expires),
    )

    recovery_title = replacement_action or "Do one 2-minute recovery action"
    conn.execute(
        "INSERT INTO recovery_quests (user_id, source_log_id, title, status) VALUES (?, ?, ?, 'pending')",
        (user_id, log_id, recovery_title),
    )

    conn.commit()
    conn.close()
    return {"xp_delta": xp_delta, "fatigue_delta": fatigue_delta, "debuff": debuff_name, "recovery": recovery_title}


def get_active_debuffs(user_id):
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM active_debuffs WHERE user_id = ? AND active = 1 ORDER BY id DESC",
        (user_id,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_recovery_quests(user_id):
    conn = get_db()
    rows = conn.execute("SELECT * FROM recovery_quests WHERE user_id = ? ORDER BY id DESC", (user_id,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def complete_recovery_quest(recovery_id, user_id):
    conn = get_db()
    row = conn.execute("SELECT * FROM recovery_quests WHERE id = ? AND user_id = ?", (recovery_id, user_id)).fetchone()
    if not row:
        conn.close()
        return False
    conn.execute("UPDATE recovery_quests SET status = 'completed' WHERE id = ?", (recovery_id,))
    conn.execute("UPDATE active_debuffs SET active = 0 WHERE user_id = ? AND active = 1", (user_id,))
    conn.commit()
    conn.close()
    player = get_player()
    update_player_xp(max(0, player["xp"] + 8))
    update_fatigue(max(0, player.get("fatigue_score", 0) - 5))
    add_currency(6)
    return True


def get_bad_habit_patterns(user_id):
    conn = get_db()
    common = conn.execute(
        """
        SELECT bh.name, COUNT(*) c
        FROM bad_habit_logs bhl
        JOIN bad_habits bh ON bh.id = bhl.bad_habit_id
        WHERE bhl.user_id = ?
        GROUP BY bh.name
        ORDER BY c DESC
        LIMIT 1
        """,
        (user_id,),
    ).fetchone()
    triggers = conn.execute(
        """
        SELECT trigger_text, COUNT(*) c
        FROM bad_habit_logs
        WHERE user_id = ? AND trigger_text IS NOT NULL AND trigger_text != ''
        GROUP BY trigger_text
        ORDER BY c DESC
        LIMIT 3
        """,
        (user_id,),
    ).fetchall()
    tod = conn.execute(
        """
        SELECT time_of_day, COUNT(*) c
        FROM bad_habit_logs
        WHERE user_id = ? AND time_of_day IS NOT NULL AND time_of_day != ''
        GROUP BY time_of_day
        ORDER BY c DESC
        LIMIT 1
        """,
        (user_id,),
    ).fetchone()
    week = conn.execute(
        """
        SELECT COUNT(*) c
        FROM bad_habit_logs
        WHERE user_id = ? AND date(created_at) >= date('now', '-7 day')
        """,
        (user_id,),
    ).fetchone()["c"]
    conn.close()
    return {
        "most_common": common["name"] if common else None,
        "common_triggers": [dict(r) for r in triggers],
        "common_time": tod["time_of_day"] if tod else None,
        "weekly_count": week,
    }


def get_phase_quest_suggestions(phase):
    mapping = {
        "Morning Preparation": ["Drink water", "Review today’s goal", "Prepare work mindset"],
        "Work Mode": ["Focus on main work task", "Take short break", "Log one work progress note"],
        "Lunch / Recovery": ["Eat properly", "Walk for 5 minutes", "Rest eyes"],
        "After Work": ["Exercise", "Study", "Personal project", "Social time"],
        "Night Reset": ["Reflect on the day", "Prepare tomorrow", "Sleep on time"],
    }
    return mapping.get(phase, [])
