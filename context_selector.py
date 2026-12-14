
import re

from context_retrieval import retrieve_context


# Estimate number of tokens
def count_tokens(text):
    return len(re.findall(r"\w+|[^\w\s]", text))


# Select memories using improved retrieval scores
def select_context(query, token_budget=100, top_k=10):

    if token_budget <= 0:
        return [], 0

    # Get memories from improved retrieval system
    results = retrieve_context(query, top_k=top_k)

    if not results:
        return [], 0

    selected_memories = []
    total_tokens = 0

    for item in results:

        memory_text = item["memory"]
        importance = item["importance"]

        similarity = item["similarity"]
        intent_score = item["intent_score"]
        final_score = item["final_score"]

        # Calculate final selection priority
        priority = (
            0.70 * final_score +
            0.30 * importance
        )

        tokens = count_tokens(memory_text)

        memory_data = {
            "id": item["id"],
            "memory": memory_text,
            "importance": importance,
            "similarity": similarity,
            "intent_score": intent_score,
            "final_score": final_score,
            "priority": round(priority, 3),
            "tokens": tokens
        }

        # Select only memories within token budget
        if total_tokens + tokens <= token_budget:

            selected_memories.append(memory_data)
            total_tokens += tokens

    return selected_memories, total_tokens


# Main program
def main():

    print("================================")
    print("     CONTEXT SELECTION SYSTEM")
    print("================================")

    while True:

        query = input(
            "\nEnter your question (or type exit): "
        )

        if query.lower().strip() == "exit":
            print("Exiting Context Selection System.")
            break

        try:

            budget_input = input(
                "Enter token budget (default 100): "
            ).strip()

            token_budget = int(budget_input) if budget_input else 100

            if token_budget <= 0:
                print("Token budget must be greater than zero.")
                continue

            selected, total_tokens = select_context(
                query,
                token_budget=token_budget
            )

            print("\nSelected Memories:\n")

            if not selected:
                print("No relevant memories fit the token budget.")

            else:

                for item in selected:

                    print("Memory:", item["memory"])
                    print("Importance:", item["importance"])
                    print("Similarity:", item["similarity"])
                    print("Intent score:", item["intent_score"])
                    print("Final score:", item["final_score"])
                    print("Priority:", item["priority"])
                    print("Tokens:", item["tokens"])
                    print("------------------------")

            print("\n========== TOKEN SUMMARY ==========")
            print("Total selected tokens:", total_tokens)
            print("Token budget:", token_budget)
            print("Remaining budget:", token_budget - total_tokens)

        except ValueError:
            print("Please enter a valid number for token budget.")

        except Exception as e:
            print("Error:", e)


if __name__ == "__main__":
    main()
