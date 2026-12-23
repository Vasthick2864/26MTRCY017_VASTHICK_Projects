"""To-Do List web app: Flask + SQLite."""
import os
import sqlite3
from datetime import date

from flask import Flask, abort, g, redirect, render_template, request, url_for

PRIORITIES = ("High", "Medium", "Low")
FILTERS = ("all", "pending", "done")


def create_app(db_path=None):
    app = Flask(__name__)
    app.config["DB_PATH"] = db_path or os.path.join(app.root_path, "todo.db")

    def db():
        if "db" not in g:
            g.db = sqlite3.connect(app.config["DB_PATH"])
            g.db.row_factory = sqlite3.Row
        return g.db

    @app.teardown_appcontext
    def close_db(_error):
        conn = g.pop("db", None)
        if conn:
            conn.close()

    with app.app_context():
        db().execute(
            """CREATE TABLE IF NOT EXISTS tasks (
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   title TEXT NOT NULL,
                   priority TEXT NOT NULL,
                   due TEXT,
                   done INTEGER NOT NULL DEFAULT 0
               )"""
        )
        db().commit()

    def read_form():
        """Validate the task form. Returns (title, priority, due)."""
        title = request.form.get("title", "").strip()
        priority = request.form.get("priority", "Medium")
        due = request.form.get("due", "").strip() or None
        if not title or len(title) > 200 or priority not in PRIORITIES:
            abort(400)
        if due:
            try:
                date.fromisoformat(due)
            except ValueError:
                abort(400)
        return title, priority, due

    def find(task_id):
        row = db().execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        if row is None:
            abort(404)
        return row

    def run(sql, args=()):
        db().execute(sql, args)
        db().commit()

    @app.get("/")
    def index():
        show = request.args.get("show", "all")
        if show not in FILTERS:
            show = "all"
        where = {"all": "", "pending": "WHERE done = 0", "done": "WHERE done = 1"}[show]
        tasks = db().execute(
            f"""SELECT * FROM tasks {where}
                ORDER BY done,
                         CASE priority WHEN 'High' THEN 0 WHEN 'Medium' THEN 1 ELSE 2 END,
                         due IS NULL, due, id"""
        ).fetchall()
        pending = db().execute("SELECT COUNT(*) FROM tasks WHERE done = 0").fetchone()[0]
        return render_template(
            "index.html", tasks=tasks, show=show, pending=pending,
            filters=FILTERS, priorities=PRIORITIES, today=date.today().isoformat(),
        )

    @app.post("/add")
    def add():
        run("INSERT INTO tasks (title, priority, due) VALUES (?, ?, ?)", read_form())
        return redirect(url_for("index"))

    @app.post("/toggle/<int:task_id>")
    def toggle(task_id):
        find(task_id)
        run("UPDATE tasks SET done = 1 - done WHERE id = ?", (task_id,))
        return redirect(url_for("index"))

    @app.route("/edit/<int:task_id>", methods=["GET", "POST"])
    def edit(task_id):
        task = find(task_id)
        if request.method == "POST":
            run("UPDATE tasks SET title = ?, priority = ?, due = ? WHERE id = ?",
                (*read_form(), task_id))
            return redirect(url_for("index"))
        return render_template("edit.html", task=task, priorities=PRIORITIES)

    @app.post("/delete/<int:task_id>")
    def delete(task_id):
        find(task_id)
        run("DELETE FROM tasks WHERE id = ?", (task_id,))
        return redirect(url_for("index"))

    return app


if __name__ == "__main__":
    create_app().run()
