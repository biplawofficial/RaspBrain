conversation_history = []


def add_message(role, content):

    conversation_history.append({
        "role": role,
        "content": content
    })

    # keep only recent messages
    if len(conversation_history) > 10:
        conversation_history.pop(0)


def get_conversation_context():

    formatted = ""

    for message in conversation_history:

        formatted += f"""
{message['role']}:
{message['content']}
"""

    return formatted
