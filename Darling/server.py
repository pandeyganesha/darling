import time
import uuid
from typing import Dict

from flask import Flask, jsonify, request

from Darling.models import Message, User

app = Flask("Darling")

# Users currently known to the server.
users: Dict[str, User] = {}

# A user is considered online if they fetched messages recently.
ONLINE_TTL_SECONDS = 15


def _now() -> float:
    return time.time()


def _is_online(user: User) -> bool:
    return (_now() - user.last_seen) <= ONLINE_TTL_SECONDS


def _mark_online(user_id: str) -> bool:
    user = users.get(user_id)
    if not user:
        return False
    user.last_seen = _now()
    return True


@app.route("/verify/", methods=["POST"])
def verify():
    payload = request.get_json(silent=True) or {}
    name = str(payload.get("name", "")).strip()

    if not name:
        return jsonify({"error": "name is required"}), 400

    user_id = "user" + str(uuid.uuid4()).replace("-", "")
    user = User(id=user_id, name=name)
    user.last_seen = _now()
    users[user_id] = user
    return jsonify({"user_id": user_id})


@app.route("/", methods=["GET", "POST"])
def chat_server():
    payload = request.get_json(silent=True) or {}
    user_id = payload.get("user_id")

    if not user_id or user_id not in users:
        return jsonify({"error": "invalid user_id"}), 400

    _mark_online(user_id)

    if request.method == "POST":
        content = str(payload.get("msg", "")).strip()
        if not content:
            return jsonify({"error": "msg cannot be empty"}), 400

        current_time = time.strftime("%H:%M:%S")
        sender_id = user_id
        receiver_id = payload.get("receiver_id", "all")

        message = Message(
            sender_id=sender_id,
            time=current_time,
            content=content,
            receiver_id=receiver_id,
        )

        # No persistence: we only queue messages for currently online users.
        for target_id, user in users.items():
            if target_id == sender_id:
                continue
            if not _is_online(user):
                user.clear_inbox()
                continue
            user.add_message(message)

        sender_name = users[sender_id].name
        print(f"{sender_name} says : {content}")

        return jsonify({"status": "sent"})

    new_msgs = []
    inbox = users[user_id].get_inbox()
    while inbox:
        msg = inbox.popleft()
        new_msgs.append(msg.to_dict())
    return jsonify(new_msgs)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
