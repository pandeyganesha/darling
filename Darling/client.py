import json
import threading
import time

import requests
import validators


def normalize_url(url: str) -> str:
    return url.rstrip("/")


# Prompt for the mode of chatting
def prompt():
    name = input("Enter your name Darling:\n").strip()
    url = ""

    role = input(
        "Mode:\n\tType 'server' for local server URL\n\tType 'url' to enter a server URL\n\tType 'exit' to exit the terminal\n"
    ).strip()

    if role == "server":
        url = "http://127.0.0.1:5000"
        print("Using local server URL http://127.0.0.1:5000")
    elif role == "url":
        while True:
            candidate = input("Enter server URL: ").strip()
            if validators.url(candidate):
                url = normalize_url(candidate)
                break
            print("Darling! It's not a valid URL. Please try again.")
    elif role == "exit":
        print("Bye Darling! See you soon!")
        raise SystemExit(0)
    else:
        print("Please enter one of the commands only. (case sensitive)")
        raise SystemExit(1)

    if not name:
        print("Name cannot be empty Darling!")
        raise SystemExit(1)

    return {"name": name, "url": url}


# Verifies the users. Authentication
def verify(name, url):
    response = requests.post(f"{url}/verify/", json={"name": name}, timeout=5)

    if response.status_code != 200:
        print("Sorry Darling! Unable to create your profile")
        raise SystemExit(1)

    body = response.json()
    user_id = body["user_id"]
    print("Darling, your profile is ready")
    return user_id


# Send messages
def send(name, url, user_id):
    while True:
        msg = input("=> ").strip()
        if not msg:
            continue
        if msg == "!quit":
            raise SystemExit(0)

        myobj = {"name": name, "msg": msg, "user_id": user_id, "receiver_id": "all"}

        response = requests.post(f"{url}/", json=myobj, timeout=5)
        if response.status_code == 200:
            print("Sent")
        else:
            print(f"Unable to send: {response.text}")


# Receive Messages
def get(url, user_id):
    while True:
        time.sleep(1)
        response = requests.get(f"{url}/", json={"user_id": user_id}, timeout=5)

        if response.status_code == 200:
            new_msgs = json.loads(response.text)
            for new_msg in new_msgs:
                print(f"{new_msg['time']} > {new_msg['sender_id']} says : {new_msg['content']}")
            continue

        print("Error fetching messages")


if __name__ == "__main__":
    data = prompt()
    user_id = verify(**data)
    get_thread = threading.Thread(target=get, args=[data["url"], user_id], daemon=True)
    send_thread = threading.Thread(target=send, args=[data["name"], data["url"], user_id])

    get_thread.start()
    send_thread.start()

    send_thread.join()
