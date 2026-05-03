from flask import Flask, jsonify, request
from flask_cors import CORS
import json, os

app = Flask(__name__)
CORS(app)

DATA_FILE = "quests.json"

# ---------- Helpers ----------
def load_data():
    if not os.path.exists(DATA_FILE):
        return {"quests": []}
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)

def next_id(quests):
    return max([q["id"] for q in quests], default=0) + 1

def calc_level(xp):
    return xp // 100 + 1

def calc_title(level):
    if level >= 20: return "Legend"
    if level >= 10: return "Champion"
    if level >= 5: return "Pathfinder"
    if level >= 2: return "Adventurer"
    return "Initiate"


# ---------- Routes ----------
@app.route("/quests", methods=["GET"])
def get_quests():
    data = load_data()
    xp = sum(q["xp"] for q in data["quests"] if q["status"] == "Complete")
    level = calc_level(xp)
    title = calc_title(level)
    return jsonify({
        "quests": data["quests"],
        "xp": xp,
        "level": level,
        "title": title
    })


@app.route("/quests/0", methods=["PUT"])
def create_quest():
    data = load_data()
    quests = data["quests"]

    quest = request.json
    quest["id"] = next_id(quests)

    # Defaults (safe for old + new quests)
    quest.setdefault("status", "Pending")
    quest.setdefault("category", "Other")
    quest.setdefault("x", 50)
    quest.setdefault("y", 50)

    # Step system defaults
    quest.setdefault("chain_id", None)
    quest.setdefault("step", 1)
    quest.setdefault("total_steps", 1)

    quests.append(quest)
    save_data(data)

    return jsonify({"quest": quest})


@app.route("/quests/<int:q_id>", methods=["PUT"])
def update_quest(q_id):
    data = load_data()
    for q in data["quests"]:
        if q["id"] == q_id:
            q.update(request.json)
            save_data(data)
            return jsonify(q)
    return jsonify({"error": "Not found"}), 404


# ---------- STEP COMPLETION (NEW) ----------
@app.route("/quests/<int:q_id>/step", methods=["POST"])
def complete_step(q_id):
    data = load_data()

    for q in data["quests"]:
        if q["id"] == q_id:
            q["status"] = "Complete"
            q["archived"] = True  # auto-hide step

            # If this is part of a chain AND not final step → no XP yet
            if q.get("chain_id") and q.get("step", 1) < q.get("total_steps", 1):
                save_data(data)
                return jsonify({
                    "message": "Step completed",
                    "final": False
                })

            # Final step OR solo quest
            save_data(data)
            return jsonify({
                "message": "Quest completed",
                "final": True
            })

    return jsonify({"error": "Not found"}), 404


# ---------- SOLO QUEST COMPLETION (UNCHANGED) ----------
@app.route("/quests/<int:q_id>/complete", methods=["POST"])
def complete_quest(q_id):
    data = load_data()
    for q in data["quests"]:
        if q["id"] == q_id:
            q["status"] = "Complete"
            q["archived"] = True  # auto-hide
            save_data(data)
            return jsonify(q)
    return jsonify({"error": "Not found"}), 404


if __name__ == "__main__":
    app.run(debug=True)
