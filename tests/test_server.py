import os
import sys

sys.path.insert(0, os.path.abspath('.'))

from Darling import server


def setup_function():
    server.users.clear()


def _register(client, name: str) -> str:
    response = client.post('/verify/', json={'name': name})
    assert response.status_code == 200
    return response.get_json()['user_id']


def test_online_user_receives_message():
    client = server.app.test_client()
    alice = _register(client, 'alice')
    bob = _register(client, 'bob')

    poll = client.get('/', json={'user_id': bob})
    assert poll.status_code == 200

    send = client.post('/', json={'user_id': alice, 'msg': 'hi bob', 'receiver_id': 'all'})
    assert send.status_code == 200

    received = client.get('/', json={'user_id': bob})
    assert received.status_code == 200
    data = received.get_json()
    assert len(data) == 1
    assert data[0]['content'] == 'hi bob'


def test_offline_user_does_not_receive_backlog():
    client = server.app.test_client()
    alice = _register(client, 'alice')
    bob = _register(client, 'bob')

    server.users[bob].last_seen = 0

    send = client.post('/', json={'user_id': alice, 'msg': 'you there?', 'receiver_id': 'all'})
    assert send.status_code == 200

    received = client.get('/', json={'user_id': bob})
    assert received.status_code == 200
    assert received.get_json() == []
