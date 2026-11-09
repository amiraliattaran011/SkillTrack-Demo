import os
import sqlite3

from flask import current_app, g


def get_db():
    if "db" not in g:
        os.makedirs(current_app.instance_path, exist_ok=True)

        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")

    return g.db


def close_db(error=None):
    db = g.pop("db", None)

    if db is not None:
        db.close()


def init_db():
    os.makedirs(current_app.instance_path, exist_ok=True)

    db = get_db()

    db.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS skills (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            category TEXT,
            level TEXT NOT NULL DEFAULT 'Beginner',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id)
                REFERENCES users(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS goals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            skill_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            deadline TEXT,
            status TEXT NOT NULL DEFAULT 'Pending',
            FOREIGN KEY (skill_id)
                REFERENCES skills(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS practice_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            skill_id INTEGER NOT NULL,
            date TEXT NOT NULL,
            duration_minutes INTEGER NOT NULL
                CHECK (duration_minutes BETWEEN 1 AND 1440),
            notes TEXT,
            FOREIGN KEY (skill_id)
                REFERENCES skills(id) ON DELETE CASCADE
        );

        CREATE INDEX IF NOT EXISTS idx_skills_user
            ON skills(user_id);

        CREATE INDEX IF NOT EXISTS idx_goals_skill
            ON goals(skill_id);

        CREATE INDEX IF NOT EXISTS idx_sessions_skill
            ON practice_sessions(skill_id);
    """)

    db.commit()
