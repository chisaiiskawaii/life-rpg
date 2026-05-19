from datetime import date, datetime, timedelta
import os
import uuid
import secrets
from functools import wraps
from flask import Flask, jsonify, render_template, request, redirect, url_for, flash, session
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
from PIL import Image
import database

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "change-this-secret")
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

database.init_db()
database.init_extended_db()

UPLOAD_DIR = os.path.join("static", "uploads", "profile_pictures")
os.makedirs(UPLOAD_DIR, exist_ok=True)
ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}

RANKS = [(1, "Rookie"), (3, "Trainee"), (5, "Adventurer"), (8, "Specialist"), (12, "Elite"), (16, "Master"), (20, "Mythic")]
NAV_ITEMS = [
    ("home", "Home"), ("quests", "Quests"), ("character", "Character"), ("skills", "Skills"),
    ("abilities", "Abilities"), ("marketplace", "Marketplace"), ("inventory", "Inventory"),
    ("progress", "Progress"), ("settings", "Settings")
]


def xp_to_reach_level(level):
    return 0 if level <= 1 else 50 * (level - 1) * level


def get_level_from_xp(total_xp):
    lvl = 1
    while xp_to_reach_level(lvl + 1) <= total_xp:
        lvl += 1
    return lvl


def get_rank(level):
    rank = "Rookie"
    for min_level, rank_name in RANKS:
        if level >= min_level:
            rank = rank_name
    return rank


def build_player_view(player):
    level = get_level_from_xp(player["xp"])
    floor = xp_to_reach_level(level)
    ceil = xp_to_reach_level(level + 1)
    span = max(1, ceil - floor)
    return {
        **player,
        "level": level,
        "rank": get_rank(level),
        "xp_into_level": player["xp"] - floor,
        "xp_needed_next": ceil - player["xp"],
        "level_span": span,
        "progress_percent": int(((player["xp"] - floor) / span) * 100),
    }


def allowed_image(filename):
    return os.path.splitext(filename.lower())[1] in ALLOWED_EXTENSIONS


def process_avatar(image_stream, output_path):
    with Image.open(image_stream) as img:
        img = img.convert("RGB")
        w, h = img.size
        side = min(w, h)
        left = (w - side) // 2
        top = (h - side) // 2
        img = img.crop((left, top, left + side, top + side)).resize((256, 256), Image.Resampling.LANCZOS)
        img.save(output_path, "WEBP", quality=85, method=6)


def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("user_id"):
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper


def ensure_ready():
    player = database.get_player()
    if not player.get("onboarding_completed"):
        return None
    return player


def update_streak_logic(player):
    today = date.today()
    last = player.get("last_streak_date")
    if not last:
        database.update_streak(1, today)
        return
    last_date = datetime.strptime(last, "%Y-%m-%d").date()
    if last_date == today:
        return
    if last_date == today - timedelta(days=1):
        database.update_streak(player["streak_days"] + 1, today)
    else:
        fx = database.get_ability_effects()
        if fx.get("streak_protect") and player["streak_days"] > 1:
            database.update_streak(max(1, player["streak_days"] - 1), today)
        else:
            database.update_streak(1, today)


@app.context_processor
def inject_globals():
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(16)
    return {"csrf_token": session["csrf_token"]}


def common_context(active_tab):
    player = build_player_view(database.get_player())
    avatar_url = "/" + player["profile_image_path"] if player.get("profile_image_path") else "/static/images/placeholder_avatar.svg"
    currency = database.get_currency()
    uid = session.get("user_id")
    schedule = database.get_schedule_settings(uid) if uid else None
    notifications = database.get_notification_settings(uid) if uid else None
    phase = database.get_day_phase(uid) if uid else "Morning Preparation"
    debuffs = database.get_active_debuffs(uid) if uid else []
    recovery = database.get_recovery_quests(uid) if uid else []
    patterns = database.get_bad_habit_patterns(uid) if uid else {}
    return {
        "player": player,
        "avatar_url": avatar_url,
        "motivation": database.get_rewards_summary_message(),
        "nav_items": NAV_ITEMS,
        "active_tab": active_tab,
        "currency": currency,
        "identity": database.get_identity_profile(),
        "phase": phase,
        "phase_suggestions": database.get_phase_quest_suggestions(phase),
        "schedule": schedule,
        "notification_settings": notifications,
        "active_debuffs": debuffs,
        "recovery_quests": recovery,
        "bad_habit_patterns": patterns,
    }


@app.route("/auth/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if len(username) < 3 or len(password) < 6:
            flash("Username must be 3+ chars and password 6+ chars.", "warning")
            return redirect(url_for("register"))
        user, created = database.get_or_create_user(username, generate_password_hash(password))
        if not created:
            flash("Username already exists.", "warning")
            return redirect(url_for("register"))
        database.ensure_user_settings(user["id"])
        session["user_id"] = user["id"]
        session["username"] = user["username"]
        flash("Account created.", "success")
        return redirect(url_for("onboarding"))
    return render_template("auth_register.html", player=None)


@app.route("/auth/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = database.get_user_by_username(username)
        if not user or not check_password_hash(user["password_hash"], password):
            flash("Invalid credentials.", "warning")
            return redirect(url_for("login"))
        database.ensure_user_settings(user["id"])
        session["user_id"] = user["id"]
        session["username"] = user["username"]
        flash("Welcome back.", "success")
        return redirect(url_for("home"))
    return render_template("auth_login.html", player=None)


@app.route("/auth/logout")
def logout():
    session.clear()
    flash("Logged out.", "success")
    return redirect(url_for("login"))


@app.route("/onboarding", methods=["GET", "POST"])
@login_required
def onboarding():
    player = database.get_player()
    if player.get("onboarding_completed"):
        return redirect(url_for("home"))
    if request.method == "POST":
        name = request.form.get("name", "Hero").strip() or "Hero"
        identity_name = request.form.get("identity_name", "Calm Strategist")
        goals = [g for g in request.form.getlist("goals") if g in database.CATEGORIES]
        database.update_player_name(name)
        database.update_identity_profile(identity_name, ",".join(goals) if goals else "Engineering")
        database.complete_onboarding()
        flash("Your growth path is ready.", "success")
        return redirect(url_for("home"))
    return render_template("onboarding.html", categories=database.CATEGORIES, identity_archetypes=database.IDENTITY_ARCHETYPES, player=None)


@app.route("/")
def root():
    if not session.get("user_id"):
        return redirect(url_for("login"))
    return redirect(url_for("home"))


@app.route("/home")
@login_required
def home():
    player = ensure_ready()
    if not player:
        return redirect(url_for("onboarding"))

    database.refresh_recurring_quests()
    generated = database.auto_generate_quests(build_player_view(player)["level"])
    if generated:
        flash(f"{len(generated)} new quests generated.", "success")

    quests = database.get_quests(sort_by="due_date")
    today = date.today().isoformat()
    todays_quests = [q for q in quests if q["status"] == "pending" and (q.get("due_date") == today or q.get("recurrence") == "daily")][:5]
    main_goal = next((q for q in quests if q["status"] == "pending" and q["difficulty"] in ("Hard", "Boss")), None)
    completed_today = database.get_completed_today_count()
    daily_progress = int((completed_today / max(1, completed_today + len(todays_quests))) * 100)

    ctx = common_context("home")
    ctx.update({"todays_quests": todays_quests, "main_goal": main_goal, "daily_progress": daily_progress})
    return render_template("home.html", **ctx)


@app.route("/quests")
@login_required
def quests_page():
    player = ensure_ready()
    if not player:
        return redirect(url_for("onboarding"))
    category = request.args.get("category", "All")
    difficulty = request.args.get("difficulty", "All")
    sort = request.args.get("sort", "due_date")
    quests = database.get_quests(category_filter=category, difficulty_filter=difficulty, sort_by=sort)
    ctx = common_context("quests")
    ctx.update({"quests": quests, "categories": ["All"] + database.CATEGORIES, "difficulties": ["All", "Easy", "Medium", "Hard", "Boss"], "selected_category": category, "selected_difficulty": difficulty, "selected_sort": sort})
    return render_template("quests.html", **ctx)


@app.route("/character")
@login_required
def character_page():
    player = ensure_ready()
    if not player:
        return redirect(url_for("onboarding"))
    chars = database.get_characters()
    active_id = database.get_player().get("active_character_id")
    active_char = next((c for c in chars if c["id"] == active_id), None)
    stats = sorted(database.get_all_stats(), key=lambda s: s["value"], reverse=True)[:3]
    equipped = database.get_equipped_cosmetics()
    ctx = common_context("character")
    ctx.update({"characters": chars, "active_character": active_char, "top_stats": stats, "equipped_cosmetics": equipped})
    return render_template("character.html", **ctx)


@app.route("/skills")
@login_required
def skills_page():
    player = ensure_ready()
    if not player:
        return redirect(url_for("onboarding"))
    stats = sorted(database.get_all_stats(), key=lambda s: s["value"], reverse=True)
    ctx = common_context("skills")
    ctx.update({"stats": stats})
    return render_template("skills.html", **ctx)


@app.route("/abilities")
@login_required
def abilities_page():
    player = ensure_ready()
    if not player:
        return redirect(url_for("onboarding"))
    abilities = database.get_abilities()
    equipped = database.get_equipped_abilities()
    ctx = common_context("abilities")
    ctx.update({"abilities": abilities, "equipped_abilities": equipped})
    return render_template("abilities.html", **ctx)


@app.route("/marketplace")
@login_required
def marketplace_page():
    player = ensure_ready()
    if not player:
        return redirect(url_for("onboarding"))
    database.refresh_marketplace_daily()
    items = database.get_marketplace_items()
    ctx = common_context("marketplace")
    ctx.update({"items": items})
    return render_template("marketplace.html", **ctx)


@app.route("/inventory")
@login_required
def inventory_page():
    player = ensure_ready()
    if not player:
        return redirect(url_for("onboarding"))
    inventory = database.get_inventory_items()
    equipped = database.get_equipped_cosmetics()
    ctx = common_context("inventory")
    ctx.update({"inventory": inventory, "equipped_cosmetics": equipped})
    return render_template("inventory.html", **ctx)


@app.route("/progress")
@login_required
def progress_page():
    player = ensure_ready()
    if not player:
        return redirect(url_for("onboarding"))
    achievements = database.get_achievements()
    metrics = database.get_completion_metrics(30)
    ctx = common_context("progress")
    ctx.update({"achievements": achievements, "metrics": metrics})
    return render_template("progress.html", **ctx)


@app.route("/settings")
@login_required
def settings_page():
    player = ensure_ready()
    if not player:
        return redirect(url_for("onboarding"))
    rewards = database.get_rewards()
    habits = database.get_bad_habits()
    work_notes = database.get_recent_work_notes(session["user_id"])
    ctx = common_context("settings")
    ctx.update({"rewards": rewards, "bad_habits": habits, "work_notes": work_notes})
    return render_template("settings.html", **ctx)


@app.route("/schedule", methods=["POST"])
@login_required
def update_schedule():
    work_days = request.form.getlist("work_days")
    payload = {
        "timezone": request.form.get("timezone", "Asia/Manila"),
        "work_days_json": str(work_days).replace("'", '"'),
        "work_start": request.form.get("work_start", "08:00"),
        "work_end": request.form.get("work_end", "17:00"),
        "lunch_start": request.form.get("lunch_start", "12:00"),
        "lunch_end": request.form.get("lunch_end", "13:00"),
        "sleep_target": request.form.get("sleep_target", "23:00"),
        "reminder_times_json": request.form.get("reminder_times_json", '["07:20","12:10","17:30","21:30"]'),
    }
    database.update_schedule_settings(session["user_id"], payload)
    flash("Schedule saved.", "success")
    return redirect(url_for("settings_page"))


@app.route("/notifications", methods=["POST"])
@login_required
def update_notifications():
    payload = {
        "browser_enabled": 1 if request.form.get("browser_enabled") == "on" else 0,
        "in_app_enabled": 1 if request.form.get("in_app_enabled") == "on" else 0,
        "quiet_hours_start": request.form.get("quiet_hours_start", "08:00"),
        "quiet_hours_end": request.form.get("quiet_hours_end", "17:00"),
        "streak_reminder_enabled": 1 if request.form.get("streak_reminder_enabled") == "on" else 0,
    }
    database.update_notification_settings(session["user_id"], payload)
    flash("Notification settings saved.", "success")
    return redirect(url_for("settings_page"))


@app.route("/work-note", methods=["POST"])
@login_required
def add_work_note():
    note = request.form.get("note", "").strip()
    if note:
        database.create_work_note(session["user_id"], note)
        flash("Work note added.", "success")
    return redirect(url_for("settings_page"))


@app.route("/bad-habit/log", methods=["POST"])
@login_required
def log_bad_habit():
    bad_habit_id = int(request.form.get("bad_habit_id", "0"))
    severity = request.form.get("severity", "Low")
    trigger_text = request.form.get("trigger", "").strip()
    time_of_day = request.form.get("time_of_day", "")
    reflection = request.form.get("reflection", "").strip()
    replacement = request.form.get("replacement_action", "").strip()

    if severity not in ("Low", "Medium", "High"):
        severity = "Low"

    result = database.log_bad_habit(session["user_id"], bad_habit_id, severity, trigger_text, time_of_day, reflection, replacement)
    player = database.get_player()
    database.update_player_xp(max(0, player["xp"] + result["xp_delta"]))
    database.update_fatigue(min(100, player.get("fatigue_score", 0) + result["fatigue_delta"]))

    flash("You slipped, but the run is not over. Recovery quest added.", "warning")
    return redirect(url_for("progress_page"))


@app.route("/recovery/complete/<int:recovery_id>", methods=["POST"])
@login_required
def complete_recovery(recovery_id):
    ok = database.complete_recovery_quest(recovery_id, session["user_id"])
    if ok:
        flash("Recovery is part of the system. Debuff removed.", "success")
    return redirect(url_for("progress_page"))


@app.route("/update-settings", methods=["POST"])
@login_required
def update_settings():
    theme_mode = request.form.get("theme_mode", "dark")
    sound_enabled = request.form.get("sound_enabled") == "on"
    database.update_player_preferences("dark" if theme_mode not in ("dark", "light") else theme_mode, sound_enabled)
    flash("Settings saved.", "success")
    return redirect(url_for("settings_page"))


@app.route("/claim-daily-reward", methods=["POST"])
@login_required
def claim_daily_reward():
    ok, msg = database.claim_daily_reward()
    flash(msg, "success" if ok else "warning")
    return redirect(url_for("marketplace_page"))


@app.route("/marketplace/buy/<int:item_id>", methods=["POST"])
@login_required
def buy_item(item_id):
    ok, msg = database.purchase_item(item_id)
    flash(msg, "success" if ok else "warning")
    return redirect(url_for("marketplace_page"))


@app.route("/inventory/equip", methods=["POST"])
@login_required
def equip_inventory_item():
    slot = request.form.get("slot_type", "frame")
    item_id = int(request.form.get("item_id", "0"))
    if database.equip_cosmetic(slot, item_id):
        flash("Cosmetic equipped.", "success")
    else:
        flash("Could not equip this item.", "warning")
    return redirect(url_for("inventory_page"))


@app.route("/upload-profile-image", methods=["POST"])
@login_required
def upload_profile_image():
    file = request.files.get("profile_image")
    if not file or not file.filename:
        return jsonify({"ok": False, "error": "No image selected."}), 400
    if not allowed_image(secure_filename(file.filename)):
        return jsonify({"ok": False, "error": "Only PNG/JPG/JPEG/WEBP are allowed."}), 400
    old_path = database.get_player().get("profile_image_path")
    unique_name = f"avatar_{uuid.uuid4().hex}.webp"
    rel_path = f"static/uploads/profile_pictures/{unique_name}"
    abs_path = os.path.join(UPLOAD_DIR, unique_name)
    try:
        process_avatar(file.stream, abs_path)
    except Exception:
        return jsonify({"ok": False, "error": "Could not process this image."}), 400
    database.update_profile_image(rel_path, avatar_type="custom")
    if old_path and old_path.startswith("static/uploads/profile_pictures/"):
        try:
            os.remove(os.path.abspath(old_path))
        except OSError:
            pass
    return jsonify({"ok": True, "image_url": "/" + rel_path + f"?v={uuid.uuid4().hex}"})


@app.route("/remove-profile-image", methods=["POST"])
@login_required
def remove_profile_image():
    old_path = database.get_player().get("profile_image_path")
    database.update_profile_image(None, avatar_type="placeholder")
    if old_path and old_path.startswith("static/uploads/profile_pictures/"):
        try:
            os.remove(os.path.abspath(old_path))
        except OSError:
            pass
    return jsonify({"ok": True, "image_url": "/static/images/placeholder_avatar.svg"})


@app.route("/add-quest", methods=["POST"])
@login_required
def add_quest():
    title = request.form.get("title", "").strip()
    category = request.form.get("category", "Engineering")
    difficulty = request.form.get("difficulty", "Easy")
    recurrence = request.form.get("recurrence", "daily")
    if not title:
        flash("Quest title is required.", "warning")
        return redirect(url_for("quests_page"))
    if category not in database.CATEGORIES:
        category = "Engineering"
    if difficulty not in database.DIFFICULTY_XP:
        difficulty = "Easy"
    if recurrence not in ("daily", "weekly", "one-time", "monthly"):
        recurrence = "daily"
    database.create_quest(title, "Simple quest.", category, difficulty, recurrence, date.today().isoformat(), source="manual")
    flash("Quest added.", "success")
    return redirect(url_for("quests_page"))


@app.route("/complete/<int:quest_id>", methods=["POST"])
@login_required
def complete_quest(quest_id):
    quest = database.get_quest(quest_id)
    if not quest or quest["status"] == "completed":
        return redirect(url_for("quests_page"))

    player = database.get_player()
    active_id = player.get("active_character_id")
    active = next((c for c in database.get_characters() if c["id"] == active_id), None)
    bonus_xp = int(quest["xp_reward"] * active["bonus_percent"] / 100) if active and active["unlocked"] and active["bonus_category"] == quest["category"] else 0

    fx = database.get_ability_effects()
    cat_bonus = 0.0
    if quest["category"] == "Engineering":
        cat_bonus += fx["engineering_bonus_pct"]
    if quest["category"] == "Social":
        cat_bonus += fx["social_bonus_pct"]
    if quest["category"] in ("Discipline", "Learning"):
        cat_bonus += fx["focus_bonus_pct"]
    if quest["category"] == "Mental Health":
        cat_bonus += fx["recovery_bonus_pct"]

    total_xp = int((quest["xp_reward"] + bonus_xp) * (1 + cat_bonus))
    total_currency = quest.get("gold_reward", database.DIFFICULTY_GOLD.get(quest["difficulty"], 10))

    database.update_player_xp(player["xp"] + total_xp)
    database.update_player_gold(player.get("gold", 0) + total_currency)
    database.add_currency(total_currency)

    stat = database.get_stat(quest["category"])
    if stat:
        database.update_stat(stat["name"], stat["value"] + total_xp)

    database.complete_quest_record(quest_id)
    database.insert_habit_history(quest)
    update_streak_logic(database.get_player())
    database.update_achievements(database.get_player())
    unlocked = database.evaluate_ability_unlocks()
    if unlocked:
        flash("Your consistency has awakened a new strength.", "success")

    drop = database.maybe_drop_loot("quest_completion")
    if drop:
        flash("A rare item has appeared: " + drop["name"], "success")

    return redirect(url_for("home", xp_gain=total_xp, gold_gain=total_currency, just_completed=1))


@app.route("/abilities/equip", methods=["POST"])
@login_required
def equip_ability():
    slot_type = request.form.get("slot_type", "secondary_1")
    player_ability_id = int(request.form.get("player_ability_id", "0"))
    ok = database.equip_ability(slot_type, player_ability_id)
    flash("Ability equipped." if ok else "Ability is locked.", "success" if ok else "warning")
    return redirect(url_for("abilities_page"))


@app.route("/abilities/activate", methods=["POST"])
@login_required
def activate_ability():
    code = request.form.get("code", "")
    ok = database.activate_ability(code)
    flash("A new trait has emerged from your growth." if ok else "Ability not available yet.", "success" if ok else "warning")
    return redirect(url_for("abilities_page"))


@app.route("/select-character/<int:character_id>", methods=["POST"])
@login_required
def select_character(character_id):
    c = database.get_character(character_id)
    if c and c["unlocked"]:
        database.select_active_character(character_id)
        flash(f"{c['name']} selected.", "success")
    return redirect(url_for("character_page"))


@app.route("/claim-reward/<int:reward_id>", methods=["POST"])
@login_required
def claim_reward(reward_id):
    reward = database.get_reward(reward_id)
    if not reward:
        return redirect(url_for("settings_page"))
    player = build_player_view(database.get_player())
    if not reward["claimed"] and player["level"] >= reward["required_level"] and player["xp"] >= reward["required_xp"] and player.get("gold", 0) >= reward.get("gold_cost", 0):
        database.update_player_gold(player["gold"] - reward["gold_cost"])
        database.claim_reward(reward_id)
        flash("Reward claimed.", "success")
    return redirect(url_for("settings_page"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=True)
