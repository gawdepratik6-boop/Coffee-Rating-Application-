from flask import Flask, render_template, redirect, url_for
import sqlite3
import os

app = Flask(__name__)
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "coffee_votes.db")


def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT NOT NULL,
            votes INTEGER NOT NULL DEFAULT 0
        )
        """
    )

    # Seed sample coffee items if the table is empty
    count = conn.execute("SELECT COUNT(*) FROM items").fetchone()[0]
    if count == 0:
        sample_items = [
            ("Espresso", "Strong and concentrated coffee shot.", 0),
            ("Cappuccino", "Espresso with steamed milk and thick foam.", 0),
            ("Latte", "Smooth espresso with plenty of steamed milk.", 0),
            ("Cold Brew", "Slow-steeped cold coffee, smooth and refreshing.", 0),
            ("Mocha", "Espresso mixed with chocolate and steamed milk.", 0),
        ]
        conn.executemany(
            "INSERT INTO items (name, description, votes) VALUES (?, ?, ?)",
            sample_items,
        )

    conn.commit()
    conn.close()


@app.route("/")
def index():
    conn = get_db_connection()
    items = conn.execute("SELECT * FROM items ORDER BY id ASC").fetchall()
    conn.close()
    return render_template("index.html", items=items)


@app.route("/vote/<int:item_id>", methods=["POST"])
def vote(item_id):
    conn = get_db_connection()
    conn.execute("UPDATE items SET votes = votes + 1 WHERE id = ?", (item_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("index"))


init_db()

if __name__ == "__main__":
    app.run(debug=True)
