from collections import deque

from .message import Message


class User:
    def __init__(self, id, name, email=None, password=None):
        self.id = id
        self.name = name
        self.inbox = deque()
        self.last_seen = 0.0

    def __repr__(self):
        return f"<User: {self.name}>"

    def get_id(self):
        return str(self.id)

    def get_name(self):
        return str(self.name)

    def add_message(self, msg: Message):
        self.inbox.append(msg)

    def get_inbox(self):
        return self.inbox

    def clear_inbox(self):
        self.inbox.clear()
