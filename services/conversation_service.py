import threading

conversation_history = []

_lock = threading.Lock()


def add_message(role, content):

    with _lock:
        conversation_history.append({
            "role": role,
            "content": content
        })

        # keep only recent messages
        if len(conversation_history) > 10:
            conversation_history.pop(0)


def get_conversation_context():

    with _lock:
        history_snapshot = list(conversation_history)

    formatted = ""

    for message in history_snapshot:
        formatted += f"{message['role']}: {message['content']}\n"

    return formatted
