import os
import time
from flask import Flask, render_template, request, redirect, url_for, flash
import mysql.connector
from mysql.connector import Error

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "change-this-secret-key")

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "db"),
    "user": os.getenv("DB_USER", "appuser"),
    "password": os.getenv("DB_PASSWORD", "apppassword"),
    "database": os.getenv("DB_NAME", "taskdb"),
    "port": int(os.getenv("DB_PORT", "3306")),
}

def get_connection():
    # Retry briefly while MySQL finishes initializing.
    last_error = None
    for _ in range(20):
        try:
            return mysql.connector.connect(**DB_CONFIG)
        except Error as exc:
            last_error = exc
            time.sleep(2)
    raise last_error

def initialize_database():
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INT AUTO_INCREMENT PRIMARY KEY,
            title VARCHAR(255) NOT NULL,
            completed BOOLEAN NOT NULL DEFAULT FALSE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    connection.commit()
    cursor.close()
    connection.close()

@app.route("/")
def index():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute("SELECT id, title, completed, created_at FROM tasks ORDER BY id DESC")
    tasks = cursor.fetchall()
    cursor.close()
    connection.close()
    return render_template("index.html", tasks=tasks)

@app.post("/add")
def add_task():
    title = request.form.get("title", "").strip()
    if not title:
        flash("Please enter a task.")
        return redirect(url_for("index"))
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("INSERT INTO tasks (title) VALUES (%s)", (title,))
    connection.commit()
    cursor.close()
    connection.close()
    flash("Task added.")
    return redirect(url_for("index"))

@app.post("/toggle/<int:task_id>")
def toggle_task(task_id):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(
        "UPDATE tasks SET completed = NOT completed WHERE id = %s", (task_id,)
    )
    connection.commit()
    cursor.close()
    connection.close()
    return redirect(url_for("index"))

@app.post("/delete/<int:task_id>")
def delete_task(task_id):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
    connection.commit()
    cursor.close()
    connection.close()
    flash("Task deleted.")
    return redirect(url_for("index"))

@app.get("/health")
def health():
    connection = get_connection()
    connection.close()
    return {"status": "ok", "database": "connected"}, 200

if __name__ == "__main__":
    initialize_database()
    app.run(host="0.0.0.0", port=5000)
