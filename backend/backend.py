import os
from datetime import date

from flask import Flask, jsonify, request

from models import Task, db

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ["DATABASE_URL"]
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {"pool_pre_ping": True}
db.init_app(app)


@app.route("/health")
def health():
    return jsonify({"status": "healthy"})


@app.route("/tasks")
def get_all_tasks():
    tasks = Task.query.order_by(Task.due_date, Task.priority).all()
    return jsonify([task.as_dict() for task in tasks])


@app.route("/tasks/important")
def get_important_tasks():
    # Nejdřív podle priority (1 = vysoká), u stejné priority podle termínu.
    tasks = Task.query.filter_by(done=False).order_by(Task.priority, Task.due_date).all()
    return jsonify([task.as_dict() for task in tasks])


@app.route("/tasks", methods=["POST"])
def add_task():
    data = request.get_json()
    title = data.get("title", "").strip()
    if not title:
        return jsonify({"error": "Úkol musí mít název"}), 400

    task = Task(
        title=title,
        due_date=date.fromisoformat(data["due_date"]),
        priority=int(data["priority"]),
        done=False,
    )
    db.session.add(task)
    db.session.commit()
    return jsonify(task.as_dict()), 201


@app.route("/tasks/<int:id>/done", methods=["POST"])
def mark_done(id):
    task = db.get_or_404(Task, id)
    task.done = True
    db.session.commit()
    return jsonify(task.as_dict())


@app.route("/tasks/<int:id>", methods=["DELETE"])
def delete_task(id):
    task = db.get_or_404(Task, id)
    db.session.delete(task)
    db.session.commit()
    return jsonify({"deleted": id})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
