import os

import re

import secrets

import uuid

from datetime import datetime, timedelta

from functools import wraps

from io import BytesIO

from flask import Blueprint, current_app, flash, g, redirect, render_template, request, session, url_for

from PIL import Image, UnidentifiedImageError

from werkzeug.security import check_password_hash, generate_password_hash

from helpers import get_db

account_bp = Blueprint("account", __name__)

PLANS = {

    "Free": {

        "name": "Free",

        "description_key": "plan_free_desc",

        "features": ["feature_track_skills", "feature_learning_goals", "feature_practice_sessions", "feature_history"],

    },

    "Plus": {

        "name": "Plus",

        "description_key": "plan_plus_desc",

        "features": ["feature_everything_free", "feature_priority_dashboard", "feature_progress_insights", "feature_30_day_demo"],

    },

    "Pro": {

        "name": "Pro",

        "description_key": "plan_pro_desc",

        "features": ["feature_everything_plus", "feature_advanced_analytics", "feature_personalized_insights", "feature_30_day_demo"],

    },

}

TRANSLATIONS = {

    "en": {

        "dashboard": "Dashboard", "skills": "Skills", "goals": "Goals", "history": "Practice History",

        "register": "Register", "login": "Log In", "profile": "My Profile", "subscription": "Subscription",

        "settings": "Settings", "logout": "Log Out", "account_label": "SkillTrack Account",

        "profile_intro": "Manage your account information and profile picture.", "profile_picture": "Profile picture",

        "image_formats": "PNG, JPG or WebP · max 2 MB", "choose_picture": "Choose a new picture",

        "upload_picture": "Upload picture", "remove_picture": "Remove picture", "account_info": "Account information",

        "username": "Username", "email": "Email address", "optional": "optional", "email_note": "Email verification is not enabled in this demo.",

        "save_profile": "Save profile", "change_password": "Change password", "current_password": "Current password",

        "new_password": "New password", "confirm_password": "Confirm new password", "update_password": "Update password",

        "personalization": "Personalization", "personalization_intro": "Make SkillTrack feel more like your workspace.",

        "appearance": "Appearance", "system_theme": "Use system setting", "light": "Light", "dark": "Dark",

        "accent_color": "Accent color", "accent_note": "Used for buttons, links and highlights.", "preview": "Preview",

        "preview_note": "Your selected accent color will appear throughout the interface.", "sample": "Sample", "save_preferences": "Save preferences",

        "choose_plan": "Choose your plan", "compare_plans": "Compare Free, Plus and Pro features.", "demo_mode": "DEMO MODE · NO REAL PAYMENT",

        "current_plan": "Your current plan", "no_expiry": "No expiry", "demo_subscription": "Demo subscription", "current_plan_badge": "Current plan",

        "switch_free": "Switch to Free", "try_demo": "Try", "demo_suffix": "(Demo)", "demo_disclaimer": "Demo only: selecting Plus or Pro simulates a 30-day subscription in your local database. No money is charged and no payment provider is contacted.",

        "language": "Language", "english": "English", "persian": "فارسی", "theme_saved_note": "Your choice is saved to your account and applies across pages.", "plan_free_desc": "A simple starting point for tracking your learning.",

        "plan_plus_desc": "For learners who want a more structured routine.", "plan_pro_desc": "For intensive, multi-skill learning workflows.",

        "feature_track_skills": "Track skills and current levels", "feature_learning_goals": "Create learning goals", "feature_practice_sessions": "Record practice sessions", "feature_history": "View practice history and totals",

        "feature_everything_free": "Everything in Free", "feature_priority_dashboard": "Priority dashboard (demo feature)", "feature_progress_insights": "Expanded progress insights (demo feature)", "feature_30_day_demo": "30-day demo subscription", "feature_everything_plus": "Everything in Plus", "feature_advanced_analytics": "Advanced analytics preview (demo feature)", "feature_personalized_insights": "Personalized learning insights preview (demo feature)",

    },

    "fa": {

        "dashboard": "داشبورد", "skills": "مهارت‌ها", "goals": "اهداف", "history": "تاریخچه تمرین",

        "register": "ثبت‌نام", "login": "ورود", "profile": "پروفایل من", "subscription": "اشتراک",

        "settings": "تنظیمات", "logout": "خروج از حساب", "account_label": "حساب SkillTrack",

        "profile_intro": "اطلاعات حساب و تصویر پروفایل خود را مدیریت کنید.", "profile_picture": "تصویر پروفایل",

        "image_formats": "PNG، JPG یا WebP · حداکثر ۲ مگابایت", "choose_picture": "انتخاب تصویر جدید",

        "upload_picture": "بارگذاری تصویر", "remove_picture": "حذف تصویر", "account_info": "اطلاعات حساب",

        "username": "نام کاربری", "email": "نشانی ایمیل", "optional": "اختیاری", "email_note": "تأیید ایمیل در این نسخه نمایشی فعال نیست.",

        "save_profile": "ذخیره پروفایل", "change_password": "تغییر رمز عبور", "current_password": "رمز عبور فعلی",

        "new_password": "رمز عبور جدید", "confirm_password": "تکرار رمز عبور جدید", "update_password": "به‌روزرسانی رمز عبور",

        "personalization": "شخصی‌سازی", "personalization_intro": "SkillTrack را مطابق سلیقه خود تنظیم کنید.",

        "appearance": "ظاهر سایت", "system_theme": "هماهنگ با تنظیمات دستگاه", "light": "روشن", "dark": "تیره",

        "accent_color": "رنگ اصلی", "accent_note": "برای دکمه‌ها، پیوندها و بخش‌های برجسته استفاده می‌شود.", "preview": "پیش‌نمایش",

        "preview_note": "رنگ انتخابی شما در بخش‌های مختلف رابط کاربری نمایش داده می‌شود.", "sample": "نمونه", "save_preferences": "ذخیره تنظیمات",

        "choose_plan": "انتخاب پلن", "compare_plans": "قابلیت‌های پلن‌های Free، Plus و Pro را مقایسه کنید.", "demo_mode": "حالت نمایشی · بدون پرداخت واقعی",

        "current_plan": "پلن فعلی شما", "no_expiry": "بدون تاریخ انقضا", "demo_subscription": "اشتراک نمایشی", "current_plan_badge": "پلن فعلی",

        "switch_free": "تغییر به Free", "try_demo": "امتحان پلن", "demo_suffix": "(نمایشی)", "demo_disclaimer": "فقط نسخه نمایشی: انتخاب Plus یا Pro یک اشتراک ۳۰ روزه در دیتابیس محلی شما شبیه‌سازی می‌کند. هیچ پولی دریافت نمی‌شود و درگاهی متصل نیست.",

        "language": "زبان", "english": "English", "persian": "فارسی", "theme_saved_note": "انتخاب شما در حساب ذخیره می‌شود و در تمام صفحات اعمال خواهد شد.", "plan_free_desc": "شروعی ساده برای پیگیری مسیر یادگیری.",

        "plan_plus_desc": "برای یادگیرندگانی که برنامه‌ای منظم‌تر می‌خواهند.", "plan_pro_desc": "برای یادگیری فشرده و مدیریت چند مهارت.",

        "feature_track_skills": "ثبت مهارت‌ها و سطح فعلی", "feature_learning_goals": "ایجاد اهداف یادگیری", "feature_practice_sessions": "ثبت جلسات تمرین", "feature_history": "مشاهده تاریخچه و مجموع زمان تمرین",

        "feature_everything_free": "تمام امکانات Free", "feature_priority_dashboard": "داشبورد با اولویت‌بندی (نمایشی)", "feature_progress_insights": "تحلیل گسترده‌تر پیشرفت (نمایشی)", "feature_30_day_demo": "اشتراک نمایشی ۳۰ روزه", "feature_everything_plus": "تمام امکانات Plus", "feature_advanced_analytics": "پیش‌نمایش تحلیل‌های پیشرفته (نمایشی)", "feature_personalized_insights": "پیش‌نمایش پیشنهادهای یادگیری شخصی‌سازی‌شده (نمایشی)",

    },

}

def login_required(view):

    @wraps(view)

    def wrapped(*args, **kwargs):

        if not session.get("user_id"):

            flash("Please log in to continue.")

            return redirect(url_for("login"))

        return view(*args, **kwargs)

    return wrapped

def _ensure_profile_columns():

    if getattr(g, "_skilltrack_profile_schema_checked", False):

        return

    db = get_db()

    existing_tables = {

        row["name"] for row in db.execute(

            "SELECT name FROM sqlite_master WHERE type='table'"

        ).fetchall()

    }

    if "users" not in existing_tables:

        return

    columns = {

        row["name"] for row in db.execute("PRAGMA table_info(users)").fetchall()

    }

    additions = {

        "email": "TEXT",

        "profile_photo": "TEXT",

        "theme": "TEXT NOT NULL DEFAULT 'system'",

        "accent_color": "TEXT NOT NULL DEFAULT '#0d6efd'",

        "language": "TEXT NOT NULL DEFAULT 'en'",

        "subscription_plan": "TEXT NOT NULL DEFAULT 'Free'",

        "subscription_until": "TEXT",

    }

    for name, definition in additions.items():

        if name not in columns:

            db.execute(f"ALTER TABLE users ADD COLUMN {name} {definition}")

    try:

        db.execute(

            "CREATE UNIQUE INDEX IF NOT EXISTS idx_users_email_unique "

            "ON users(email) WHERE email IS NOT NULL AND email <> ''"

        )

    except Exception:

        # Existing duplicate email data should not prevent the app from starting.

        pass

    db.commit()

    g._skilltrack_profile_schema_checked = True

@account_bp.before_app_request

def ensure_profile_schema():

    _ensure_profile_columns()

def _csrf_token():

    token = session.get("_csrf_token")

    if not token:

        token = secrets.token_urlsafe(32)

        session["_csrf_token"] = token

    return token

def _csrf_ok():

    submitted = request.form.get("_csrf_token", "")

    expected = session.get("_csrf_token", "")

    return bool(submitted and expected and secrets.compare_digest(submitted, expected))

@account_bp.app_context_processor

def profile_template_context():

    user = None

    if session.get("user_id"):

        user = get_db().execute(

            "SELECT id, username, email, profile_photo, theme, accent_color, language, "

            "subscription_plan, subscription_until FROM users WHERE id = ?",

            (session["user_id"],)

        ).fetchone()

    lang = user["language"] if user and user["language"] in TRANSLATIONS else "en"

    def translate(key):

        return TRANSLATIONS[lang].get(key, TRANSLATIONS["en"].get(key, key))

    return {"current_user": user, "account_csrf_token": _csrf_token, "t": translate}

def _csrf_redirect(endpoint):

    if not _csrf_ok():

        flash("Your form session expired. Please try again.")

        return redirect(url_for(endpoint))

    return None

@account_bp.route("/profile", methods=["GET", "POST"])

@login_required

def profile():

    db = get_db()

    user_id = session["user_id"]

    if request.method == "POST":

        error = _csrf_redirect("account.profile")

        if error:

            return error

        username = request.form.get("username", "").strip()

        email = request.form.get("email", "").strip().lower()

        if len(username) < 3 or len(username) > 80:

            flash("Username must be between 3 and 80 characters.")

            return redirect(url_for("account.profile"))

        if email and (

            len(email) > 254 or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email)

        ):

            flash("Please enter a valid email address.")

            return redirect(url_for("account.profile"))

        if db.execute(

            "SELECT id FROM users WHERE username = ? AND id <> ?",

            (username, user_id)

        ).fetchone():

            flash("That username is already taken.")

            return redirect(url_for("account.profile"))

        if email and db.execute(

            "SELECT id FROM users WHERE email = ? AND id <> ?",

            (email, user_id)

        ).fetchone():

            flash("That email address is already in use.")

            return redirect(url_for("account.profile"))

        db.execute(

            "UPDATE users SET username = ?, email = ? WHERE id = ?",

            (username, email or None, user_id)

        )

        db.commit()

        session["username"] = username

        flash("Profile information updated.")

        return redirect(url_for("account.profile"))

    user = db.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()

    return render_template("profile.html", user=user)

@account_bp.route("/profile/password", methods=["POST"])

@login_required

def change_password():

    error = _csrf_redirect("account.profile")

    if error:

        return error

    db = get_db()

    user = db.execute(

        "SELECT password_hash FROM users WHERE id = ?", (session["user_id"],)

    ).fetchone()

    current = request.form.get("current_password", "")

    new = request.form.get("new_password", "")

    confirmation = request.form.get("confirmation", "")

    if not user or not check_password_hash(user["password_hash"], current):

        flash("Your current password is incorrect.")

        return redirect(url_for("account.profile"))

    if len(new) < 8:

        flash("The new password must be at least 8 characters.")

        return redirect(url_for("account.profile"))

    if new != confirmation:

        flash("The new passwords do not match.")

        return redirect(url_for("account.profile"))

    db.execute(

        "UPDATE users SET password_hash = ? WHERE id = ?",

        (generate_password_hash(new), session["user_id"])

    )

    db.commit()

    flash("Password changed successfully.")

    return redirect(url_for("account.profile"))

@account_bp.route("/profile/photo", methods=["POST"])

@login_required

def upload_profile_photo():

    error = _csrf_redirect("account.profile")

    if error:

        return error

    upload = request.files.get("photo")

    if not upload or not upload.filename:

        flash("Choose an image file first.")

        return redirect(url_for("account.profile"))

    try:

        raw = upload.read()

        if not raw or len(raw) > 2 * 1024 * 1024:

            flash("The image must be smaller than 2 MB.")

            return redirect(url_for("account.profile"))

        with Image.open(BytesIO(raw)) as probe:

            if probe.format not in {"PNG", "JPEG", "WEBP"}:

                flash("Use a PNG, JPG, or WebP image.")

                return redirect(url_for("account.profile"))

            if probe.width * probe.height > 20_000_000:

                flash("The image dimensions are too large.")

                return redirect(url_for("account.profile"))

            probe.verify()

        with Image.open(BytesIO(raw)) as image:

            image = image.convert("RGBA")

            image.thumbnail((512, 512))

            output = BytesIO()

            image.save(output, format="PNG", optimize=True)

            safe_image = output.getvalue()

    except (UnidentifiedImageError, OSError, Image.DecompressionBombError, ValueError):

        flash("The uploaded file is not a valid supported image.")

        return redirect(url_for("account.profile"))

    upload_dir = os.path.join(current_app.static_folder, "uploads", "avatars")

    os.makedirs(upload_dir, exist_ok=True)

    filename = uuid.uuid4().hex + ".png"

    with open(os.path.join(upload_dir, filename), "wb") as target:

        target.write(safe_image)

    db = get_db()

    old = db.execute(

        "SELECT profile_photo FROM users WHERE id = ?", (session["user_id"],)

    ).fetchone()

    db.execute(

        "UPDATE users SET profile_photo = ? WHERE id = ?",

        (filename, session["user_id"])

    )

    db.commit()

    if old and old["profile_photo"]:

        old_name = os.path.basename(old["profile_photo"])

        old_path = os.path.join(upload_dir, old_name)

        if os.path.isfile(old_path) and old_name != filename:

            try:

                os.remove(old_path)

            except OSError:

                pass

    flash("Profile picture updated.")

    return redirect(url_for("account.profile"))

@account_bp.route("/profile/photo/remove", methods=["POST"])

@login_required

def remove_profile_photo():

    error = _csrf_redirect("account.profile")

    if error:

        return error

    db = get_db()

    row = db.execute(

        "SELECT profile_photo FROM users WHERE id = ?", (session["user_id"],)

    ).fetchone()

    db.execute("UPDATE users SET profile_photo = NULL WHERE id = ?", (session["user_id"],))

    db.commit()

    if row and row["profile_photo"]:

        filename = os.path.basename(row["profile_photo"])

        path = os.path.join(current_app.static_folder, "uploads", "avatars", filename)

        if os.path.isfile(path):

            try:

                os.remove(path)

            except OSError:

                pass

    flash("Profile picture removed.")

    return redirect(url_for("account.profile"))


@account_bp.route("/settings", methods=["GET", "POST"])
@login_required
def settings():
    db = get_db()

    if request.method == "POST":
        error = _csrf_redirect("account.settings")
        if error:
            return error

        theme = request.form.get("theme", "system")
        color = request.form.get("accent_color", "#0d6efd").lower()
        language = request.form.get("language", "en")

        if theme not in {"light", "dark", "system"}:
            flash("Please select a valid theme.")
            return redirect(url_for("account.settings"))

        if not re.fullmatch(r"#[0-9a-f]{6}", color):
            flash("Please choose a valid accent color.")
            return redirect(url_for("account.settings"))

        if language not in {"en", "fa"}:
            flash("Please select a valid language.")
            return redirect(url_for("account.settings"))

        db.execute(
            """
            UPDATE users
            SET theme = ?, accent_color = ?, language = ?
            WHERE id = ?
            """,
            (theme, color, language, session["user_id"])
        )
        db.commit()

        flash("Your preferences have been saved.")
        return redirect(url_for("account.settings"))

    user = db.execute(
        """
        SELECT theme, accent_color, language
        FROM users
        WHERE id = ?
        """,
        (session["user_id"],)
    ).fetchone()

    user = dict(user) if user else {}

    return render_template("settings.html", user=user)


@account_bp.route("/subscription", methods=["GET", "POST"])

@login_required

def subscription():

    db = get_db()

    user_id = session["user_id"]

    user = db.execute(

        "SELECT subscription_plan, subscription_until FROM users WHERE id = ?",

        (user_id,)

    ).fetchone()

    plan = user["subscription_plan"] or "Free"

    until = user["subscription_until"]

    if plan in {"Plus", "Pro"} and until:

        try:

            if datetime.fromisoformat(until) <= datetime.utcnow():

                plan, until = "Free", None

                db.execute(

                    "UPDATE users SET subscription_plan = 'Free', subscription_until = NULL WHERE id = ?",

                    (user_id,)

                )

                db.commit()

        except ValueError:

            plan, until = "Free", None

    if request.method == "POST":

        error = _csrf_redirect("account.subscription")

        if error:

            return error

        selected = request.form.get("plan", "")

        if selected not in PLANS:

            flash("Please select a valid plan.")

            return redirect(url_for("account.subscription"))

        if selected == "Free":

            db.execute(

                "UPDATE users SET subscription_plan = 'Free', subscription_until = NULL WHERE id = ?",

                (user_id,)

            )

            db.commit()

            flash("Your demo plan is now Free.")

        else:

            expires = (datetime.utcnow() + timedelta(days=30)).replace(microsecond=0)

            db.execute(

                "UPDATE users SET subscription_plan = ?, subscription_until = ? WHERE id = ?",

                (selected, expires.isoformat(), user_id)

            )

            db.commit()

            flash(f"Demo only: {selected} is active for 30 days. No payment was processed.")

        return redirect(url_for("account.subscription"))

    user = db.execute(

        "SELECT subscription_plan, subscription_until FROM users WHERE id = ?",

        (user_id,)

    ).fetchone()

    return render_template(

        "subscription.html", plans=PLANS,

        current_plan=user["subscription_plan"] or "Free",

        subscription_until=user["subscription_until"]

    )
