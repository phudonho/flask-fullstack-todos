import os
from datetime import datetime
from flask import Flask, jsonify, request, abort, send_from_directory, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_PATH = os.path.join(BASE_DIR, "app.db")

app = Flask(
    __name__,
    static_folder=os.path.join(BASE_DIR, "..", "frontend"),
    template_folder=os.path.join(BASE_DIR, "..", "frontend"),
)
CORS(app)  # allow cross-origin for dev convenience

app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{DB_PATH}"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

class Todo(db.Model):
    __tablename__ = "todos"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    done = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "done": self.done,
            "created_at": self.created_at.isoformat(),
        }

with app.app_context():
    db.create_all()

# --- API ---
@app.get("/api/health")
def health():
    return jsonify(status="ok")

@app.get("/api/todos")
def list_todos():
    todos = Todo.query.order_by(Todo.created_at.desc()).all()
    return jsonify([t.to_dict() for t in todos])

@app.post("/api/todos")
def create_todo():
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    if not title:
        abort(400, description="Field 'title' is required")
    t = Todo(title=title, done=bool(data.get("done", False)))
    db.session.add(t)
    db.session.commit()
    return jsonify(t.to_dict()), 201

@app.put("/api/todos/<int:todo_id>")
def update_todo(todo_id: int):
    t = Todo.query.get(todo_id)
    if not t:
        abort(404, description="Todo not found")
    data = request.get_json(silent=True) or {}
    if "title" in data:
        title = (data.get("title") or "").strip()
        if not title:
            abort(400, description="Field 'title' cannot be empty")
        t.title = title
    if "done" in data:
        t.done = bool(data.get("done"))
    db.session.commit()
    return jsonify(t.to_dict())

@app.delete("/api/todos/<int:todo_id>")
def delete_todo(todo_id: int):
    t = Todo.query.get(todo_id)
    if not t:
        abort(404, description="Todo not found")
    db.session.delete(t)
    db.session.commit()
    return jsonify({"deleted": todo_id})

# --- Serve Frontend ---
@app.route("/")
def index():
    # Serve index.html from frontend folder
    return render_template("index.html")

@app.route("/<path:path>")
def static_proxy(path):
    # Serve other assets (js/css)
    root = os.path.join(BASE_DIR, "..", "frontend")
    return send_from_directory(root, path)

# --- Error handlers ---
@app.errorhandler(400)
def handle_400(err):
    return jsonify(error="bad_request", message=str(err.description)), 400

@app.errorhandler(404)
def handle_404(err):
    # For API paths, return JSON 404. For front-end routes, fall back to index.html.
    if request.path.startswith("/api/"):
        return jsonify(error="not_found", message=str(err.description)), 404
    return render_template("index.html")

if __name__ == "__main__":
    port = int(os.getenv("PORT", "5001"))
    app.run(host="0.0.0.0", port=port, debug=True)
