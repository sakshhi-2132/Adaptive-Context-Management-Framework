
import sqlite3
from pathlib import Path

from memory_manager import extract_memories, save_memory

# Use the same project database
DB_PATH = Path(__file__).resolve().parent / "database" / "chat_memory.db"


def save_conversation(user_message, ai_response):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO conversations (user_message, ai_response)
        VALUES (?, ?)
    """, (user_message, ai_response))

    conn.commit()
    conn.close()

    print("Conversation saved successfully!")

    # Extract useful information from the user's message
    memories = extract_memories(user_message)

    if memories:
        print("\nChecking important information...")

        for memory_text, importance in memories:
            save_memory(memory_text, importance)

        print("Memory extraction completed.")
    else:
        print("No important information found in this message.")


def get_conversations():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, user_message, ai_response, timestamp
        FROM conversations
        ORDER BY id
    """)

    records = cursor.fetchall()
    conn.close()

    return records


if __name__ == "__main__":

    print("=== Conversation Manager ===")

    user = input("Enter your message: ")
    response = input("Enter AI response (test): ")

    save_conversation(user, response)

    print("\n=== Conversation History ===")

    history = get_conversations()

    for chat in history:
        print("\nID:", chat[0])
        print("User:", chat[1])
        print("AI:", chat[2])
        print("Time:", chat[3])
