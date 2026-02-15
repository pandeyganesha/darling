from typing import List

from .message import Message


class Chat:
    def __init__(self) -> None:
        self.chat = []

    def add(self, message: Message):
        self.chat.append(message)

    def get_chat(self) -> List[Message]:
        return self.chat
