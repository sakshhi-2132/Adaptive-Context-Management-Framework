
import sqlite3
import re
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "database" / "chat_memory.db"


def connect_db():
    return sqlite3.connect(DB_PATH)


def get_memories():
    conn = connect_db()

    try:
        cursor = conn.cursor()
        cursor.execute("PRAGMA table_info(memories)")
        columns = [col[1] for col in cursor.fetchall()]

        if not columns:
            raise ValueError("Memories table not found.")

        memory_col = next(
            (c for c in ["memory", "content", "memory_text", "text"]
             if c in columns),
            None
        )

        if memory_col is None:
            raise ValueError(f"Memory column not found: {columns}")

        importance_col = "importance" if "importance" in columns else None
        id_col = "id" if "id" in columns else None

        id_field = f'"{id_col}"' if id_col else "rowid"
        importance_field = (
            f'"{importance_col}"' if importance_col else "0.5"
        )

        cursor.execute(f"""
            SELECT {id_field}, "{memory_col}", {importance_field}
            FROM memories
        """)

        rows = cursor.fetchall()

        return [
            {
                "id": row[0],
                "memory": str(row[1]),
                "importance": float(row[2] or 0.5)
            }
            for row in rows if row[1]
        ]

    finally:
        conn.close()


def clean_text(text):
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


# Expand questions using their meaning
def expand_query(query):

    q = clean_text(query)
    words = q.split()

    expanded = q

    # Name-related questions
    if "name" in words or "called" in words:
        expanded += " my name identity person named"

    # Education-related questions
    if any(word in words for word in
           ["study", "studying", "studies", "education", "college"]):
        expanded += " student education course degree AIML learning"

    # Current project-related questions
    if any(word in words for word in
           ["project", "developing", "development"]):
        expanded += " my current final year academic project"

    # Programming-related questions
    if any(word in words for word in
           ["programming", "language", "coding", "learning"]):
        expanded += " Python programming language coding"

    # Internship-related questions
    if any(word in words for word in
           ["internship", "intern", "training"]):
        expanded += " internship training gait recognition DINOv2"

    return expanded


def get_intent_score(query, memory):

    q = clean_text(query)
    m = clean_text(memory)

    words = q.split()
    score = 0.0

    # Prefer personal-name memories for name questions
    if "name" in words and "name" in m:
        score += 0.8

    # Prefer education memories for study questions
    if any(w in words for w in
           ["study", "studying", "education", "college"]):
        if "student" in m or "aiml" in m:
            score += 0.5

    # Prefer the current project over internship projects
    if any(w in words for w in
           ["project", "developing", "development"]):

        if "my project" in m or "context management" in m:
            score += 0.7

        if "internship" in m:
            score -= 0.4

    # Prefer programming memories for language questions
    if any(w in words for w in
           ["programming", "language", "coding"]):
        if "python" in m:
            score += 0.7

    # Prefer internship memories for internship questions
    if any(w in words for w in ["internship", "intern", "training"]):
        if "internship" in m or "gait" in m:
            score += 0.7

    return score


def retrieve_context(query, top_k=3):

    memories = get_memories()

    if not memories:
        return []

    query = clean_text(query)

    if not query:
        return []

    expanded_query = clean_text(expand_query(query))

    memory_texts = [
        clean_text(item["memory"]) for item in memories
    ]

    valid_data = [
        (memory, text)
        for memory, text in zip(memories, memory_texts)
        if text
    ]

    if not valid_data:
        return []

    memories = [item[0] for item in valid_data]
    memory_texts = [item[1] for item in valid_data]

    vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2),
        sublinear_tf=True
    )

    try:
        memory_vectors = vectorizer.fit_transform(memory_texts)
        query_vector = vectorizer.transform([expanded_query])
    except ValueError:
        return []

    similarities = cosine_similarity(
        query_vector, memory_vectors
    ).flatten()

    results = []

    for i, memory in enumerate(memories):

        similarity = float(similarities[i])
        intent_score = get_intent_score(
            query, memory["memory"]
        )

        final_score = similarity + intent_score

        results.append({
            "id": memory["id"],
            "memory": memory["memory"],
            "importance": memory["importance"],
            "similarity": round(similarity, 3),
            "intent_score": round(intent_score, 3),
            "final_score": round(final_score, 3)
        })

    results.sort(
        key=lambda x: x["final_score"],
        reverse=True
    )

    relevant_memories = [
        item for item in results
        if item["final_score"] >= 0.05
    ]

    return relevant_memories[:top_k]


if __name__ == "__main__":

    print("=== Improved Context Retrieval System ===")

    while True:

        query = input("\nEnter your question (or exit): ")

        if query.lower().strip() == "exit":
            break

        results = retrieve_context(query)

        if not results:
            print("\nNo relevant memories found.")
            continue

        print("\nRelevant Memories:\n")

        for item in results:
            print("Memory:", item["memory"])
            print("Similarity:", item["similarity"])
            print("Intent score:", item["intent_score"])
            print("Final score:", item["final_score"])
            print("------------------------")
