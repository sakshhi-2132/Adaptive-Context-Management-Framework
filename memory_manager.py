
import sqlite3
import re
from pathlib import Path


# Database path
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "database" / "chat_memory.db"


# Important information patterns
IMPORTANT_PATTERNS = [
    r"\bi am\b",
    r"\bmy name is\b",
    r"\bi study\b",
    r"\bi am studying\b",
    r"\bmy goal is\b",
    r"\bi prefer\b",
    r"\bmy project is\b",
    r"\bmy project\b",
    r"\bi like\b",
    r"\bi work\b",
    r"\bi use\b",
    r"\bremember that\b",
    r"\bi want\b",
    r"\bmy college\b",
    r"\bmy course\b"
]


# Connect to existing database
def connect_db():

    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Database not found: {DB_PATH}"
        )

    return sqlite3.connect(DB_PATH)


# Detect existing database columns
def get_schema(cursor):

    cursor.execute("PRAGMA table_info(memories)")

    columns = [row[1] for row in cursor.fetchall()]

    if not columns:
        raise ValueError("Memories table does not exist.")

    memory_col = next(
        (
            col for col in
            ["memory_text", "memory", "content", "text"]
            if col in columns
        ),
        None
    )

    if memory_col is None:
        raise ValueError(
            f"Memory text column not found. Columns: {columns}"
        )

    id_col = "id" if "id" in columns else None

    importance_col = (
        "importance" if "importance" in columns else None
    )

    return id_col, memory_col, importance_col


# Extract important memories from conversation
def extract_memories(message):

    sentences = re.split(
        r'(?<=[.!?])\s+',
        message.strip()
    )

    memories = []

    for sentence in sentences:

        sentence = sentence.strip()

        if not sentence:
            continue

        score = sum(
            1 for pattern in IMPORTANT_PATTERNS
            if re.search(pattern, sentence, re.IGNORECASE)
        )

        if score > 0:

            importance = min(
                0.9,
                0.6 + (score * 0.1)
            )

            memories.append((sentence, importance))

    return memories


# Save new memory
def save_memory(memory_text, importance):

    memory_text = memory_text.strip()

    if not memory_text:
        return False

    conn = connect_db()

    try:

        cursor = conn.cursor()

        id_col, memory_col, importance_col = get_schema(cursor)

        # Check duplicate memory
        cursor.execute(
            f'''
            SELECT 1 FROM memories
            WHERE LOWER(TRIM("{memory_col}")) = LOWER(TRIM(?))
            LIMIT 1
            ''',
            (memory_text,)
        )

        if cursor.fetchone():
            return False

        # Prepare insert columns
        insert_columns = [f'"{memory_col}"']
        values = [memory_text]

        if importance_col:
            insert_columns.append(f'"{importance_col}"')
            values.append(importance)

        placeholders = ", ".join(["?"] * len(values))

        query = f'''
            INSERT INTO memories ({", ".join(insert_columns)})
            VALUES ({placeholders})
        '''

        cursor.execute(query, values)

        conn.commit()

        return True

    finally:
        conn.close()


# Display all saved memories
def get_memories():

    conn = connect_db()

    try:

        cursor = conn.cursor()

        id_col, memory_col, importance_col = get_schema(cursor)

        id_field = f'"{id_col}"' if id_col else "rowid"

        importance_field = (
            f'"{importance_col}"'
            if importance_col else "0.5"
        )

        cursor.execute(f'''
            SELECT {id_field}, "{memory_col}", {importance_field}
            FROM memories
            ORDER BY {id_field}
        ''')

        return cursor.fetchall()

    finally:
        conn.close()


# Update an existing memory
def update_memory(memory_id, new_text=None, new_importance=None):

    conn = connect_db()

    try:

        cursor = conn.cursor()

        id_col, memory_col, importance_col = get_schema(cursor)

        if not id_col:
            raise ValueError("An id column is required for updating.")

        cursor.execute(
            f'SELECT 1 FROM memories WHERE "{id_col}" = ?',
            (memory_id,)
        )

        if not cursor.fetchone():
            return False

        updates = []
        values = []

        if new_text is not None:

            new_text = new_text.strip()

            if not new_text:
                raise ValueError("Memory text cannot be empty.")

            cursor.execute(
                f'''
                SELECT 1 FROM memories
                WHERE LOWER(TRIM("{memory_col}")) = LOWER(TRIM(?))
                AND "{id_col}" != ?
                LIMIT 1
                ''',
                (new_text, memory_id)
            )

            if cursor.fetchone():
                raise ValueError("This memory already exists.")

            updates.append(f'"{memory_col}" = ?')
            values.append(new_text)

        if new_importance is not None:

            if not 0 <= new_importance <= 1:
                raise ValueError("Importance must be between 0 and 1.")

            if importance_col:
                updates.append(f'"{importance_col}" = ?')
                values.append(new_importance)

        if not updates:
            return False

        values.append(memory_id)

        query = f'''
            UPDATE memories
            SET {", ".join(updates)}
            WHERE "{id_col}" = ?
        '''

        cursor.execute(query, values)

        conn.commit()

        return cursor.rowcount > 0

    finally:
        conn.close()


# Delete unwanted memory
def delete_memory(memory_id):

    conn = connect_db()

    try:

        cursor = conn.cursor()

        id_col, memory_col, importance_col = get_schema(cursor)

        if not id_col:
            raise ValueError("An id column is required for deleting.")

        cursor.execute(
            f'DELETE FROM memories WHERE "{id_col}" = ?',
            (memory_id,)
        )

        deleted = cursor.rowcount > 0

        conn.commit()

        return deleted

    finally:
        conn.close()


# Main program
def main():

    print("\n================================")
    print("         MEMORY MANAGER")
    print("================================")

    while True:

        print("\n1. Add memories from conversation")
        print("2. View all memories")
        print("3. Update a memory")
        print("4. Delete a memory")
        print("5. Exit")

        choice = input("\nEnter your choice: ").strip()

        try:

            if choice == "1":

                message = input("\nEnter your conversation: ")

                selected_memories = extract_memories(message)

                if not selected_memories:
                    print("\nNo important memories found.")

                for memory, importance in selected_memories:

                    saved = save_memory(memory, importance)

                    if saved:
                        print("\nMemory saved:", memory)
                        print("Importance:", importance)

                    else:
                        print("\nMemory already exists:", memory)

            elif choice == "2":

                print("\n========== ALL SAVED MEMORIES ==========")

                records = get_memories()

                if not records:
                    print("No memories stored.")

                for item in records:

                    print(
                        "\nID:", item[0],
                        "| Memory:", item[1],
                        "| Importance:", item[2]
                    )

            elif choice == "3":

                memory_id = int(
                    input("\nEnter memory ID to update: ")
                )

                new_text = input(
                    "Enter new memory text (leave blank to keep): "
                ).strip()

                importance_input = input(
                    "Enter new importance (leave blank to keep): "
                ).strip()

                new_importance = (
                    float(importance_input)
                    if importance_input else None
                )

                updated = update_memory(
                    memory_id,
                    new_text if new_text else None,
                    new_importance
                )

                if updated:
                    print("\nMemory updated successfully.")
                else:
                    print("\nMemory not updated. Check the ID or values.")

            elif choice == "4":

                memory_id = int(
                    input("\nEnter memory ID to delete: ")
                )

                deleted = delete_memory(memory_id)

                if deleted:
                    print("\nMemory deleted successfully.")
                else:
                    print("\nMemory ID not found.")

            elif choice == "5":

                print("\nExiting Memory Manager.")
                break

            else:

                print("\nInvalid choice. Enter 1 to 5.")

        except ValueError as e:

            print("\nInvalid input:", e)

        except Exception as e:

            print("\nError:", e)


if __name__ == "__main__":
    main()
