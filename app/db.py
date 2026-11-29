"""
Handles SQLite (db) queries, commits, and schema setup
"""
import sqlite3

from flask import current_app, g
from .init_db import SCHEMA

def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db

def init_db(app):
    connection = sqlite3.connect(app.config["DATABASE"])
    connection.execute("PRAGMA foreign_keys = ON")
    connection.executescript(SCHEMA)
    connection.close()

def get_public_recipes():
    return get_db().execute(
        "SELECT * FROM recipes WHERE is_public = 1 ORDER BY id"
    ).fetchall()

def insert_recipe(title, ingredients, instructions, is_public, owner_id):
    db = get_db()
    try:
        cur = db.execute(  # Execute one insert; parameter values stay separate from SQL syntax.
            "INSERT INTO recipes (title, ingredients, instructions, is_public, owner_id)"
            " VALUES (?, ?, ?, ?, ?)",
            (
                title,
                ingredients,
                instructions,
                1 if is_public else 0,
                owner_id
            ),
        )
        db.commit()
    except sqlite3.IntegrityError:
        raise
    
    row = db.execute(
        "SELECT * FROM recipes WHERE id = ?", (cur.lastrowid,)  # lastrowid is the inserted recipe's ID.
    ).fetchone()

    return row

def find_user_by_username(username):
    return get_db().execute(
        "SELECT * FROM users WHERE username = ?",
        (username,),
    ).fetchone()

def insert_user(username, email, password_hash):
    db = get_db()
    cursor = db.execute(
        """
        INSERT INTO users (username, email, password_hash)
        VALUES (?, ?, ?)
        """,
        (username, email, password_hash),
    )
    db.commit()
    return cursor.lastrowid

def find_recipe(recipe_id):
    return get_db().execute(
        "SELECT * FROM recipes WHERE id = ?",
        (recipe_id,)
    ).fetchone()
