import os
from uuid import uuid4
import json
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

CHAT_FOLDER = os.getenv("CHAT_FOLDER") or "chat_history"


# Save a chat. path=None means a brand new chat, so we create a file name.
# Returns the path of the chat file
def save_chat(path, messages):
    os.makedirs(CHAT_FOLDER, exist_ok=True)

    if path is None:
        fileName = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        path = os.path.join(CHAT_FOLDER, f"{fileName}_{uuid4().hex}.json")

    data = {
        "title": messages[0]["content"][:40],
        "updated": datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f"),
        "messages": messages,
    }

    # Write to a temporary file first, then replace the real file in one step
    tmp_path = f"{path}.{uuid4().hex}.tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    os.replace(tmp_path, path)

    return path


# Load one chat. Returns None if the file is missing, broken or not a chat.
def load_chat(path):
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError, RecursionError):
        return None
    if not isinstance(data, dict):
        return None
    if not all(isinstance(data.get(k, ""), str) for k in ("updated", "title")):
        return None
    messages = data.get("messages")
    if not isinstance(messages, list) or not messages:
        return None
    expected = "user"
    pending = set()
    for msg in messages:
        if not isinstance(msg, dict) or msg.get("role") != expected or not isinstance(msg.get("content"), str):
            return None
        if expected == "user":
            expected = "assistant"
        elif expected == "tool":
            key = msg.get("tool_call_id")
            if not isinstance(key, str) or key not in pending:
                return None
            pending.remove(key)
            if not pending:
                expected = "assistant"
        else:
            calls = msg.get("tool_calls", [])
            if not isinstance(calls, list):
                return None
            for call in calls:
                if not isinstance(call, dict) or call.get("type") != "function":
                    return None
                key, fn = call.get("id"), call.get("function")
                if not isinstance(key, str) or not key or key in pending:
                    return None
                if not isinstance(fn, dict) or not all(isinstance(fn.get(k), str) for k in ("name", "arguments")):
                    return None
                pending.add(key)
            expected = "tool" if pending else "user"
    return data if expected == "user" else None


# List saved chats, most recently used first.
def list_chats():
    if not os.path.exists(CHAT_FOLDER):
        return []

    chats = []
    for chat_file_name in os.listdir(CHAT_FOLDER):
        if not chat_file_name.endswith(".json"):
            continue

        path = os.path.join(CHAT_FOLDER, chat_file_name)
        data = load_chat(path)
        if data is None:
            print(f"Skipped unreadable chat file: {chat_file_name}")
            continue

        chats.append(
            {
                "path": path,
                "title": data.get("title", "(untitled)"),
                "updated": data.get("updated", ""),
                "count": len(data["messages"]),
            }
        )

    chats.sort(key=lambda c: c["updated"], reverse=True)
    return chats