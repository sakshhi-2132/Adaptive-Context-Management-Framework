 
import sqlite3
import os

# Create database folder
os.makedirs("database", exist_ok=True)

# Connect to database
conn = sqlite3.connect("database/chat_memory.db")

cursor = conn.cursor()

# Create conversations table
cursor.execute("""
CREATE TABLE IF NOT EXISTS conversations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_message TEXT NOT NULL,
    ai_response TEXT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
)
""")

# Create memories table
cursor.execute("""
CREATE TABLE IF NOT EXISTS memories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    memory_text TEXT NOT NULL,
    importance REAL DEFAULT 0.5,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
)
""")

conn.commit()
conn.close()

print("Database created successfully!")
print("Conversations and Memories tables are ready.")
