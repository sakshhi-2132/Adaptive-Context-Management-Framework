
from context_selector import select_context


# Build final context
def build_context(query, token_budget=100):

    # Get selected memories
    selected_memories, total_tokens = select_context(
        query,
        token_budget=token_budget
    )

    if not selected_memories:
        return "", [], 0

    # Combine selected memories
    context = "\n".join(
        item["memory"] for item in selected_memories
    )

    return context, selected_memories, total_tokens


# Main program
def main():

    print("================================")
    print("      CONTEXT MANAGEMENT SYSTEM")
    print("================================")

    while True:

        query = input(
            "\nEnter your question (or type exit): "
        )

        if query.lower().strip() == "exit":
            print("Exiting Context Management System.")
            break

        try:

            budget_input = input(
                "Enter token budget (default 100): "
            ).strip()

            token_budget = int(budget_input) if budget_input else 100

            if token_budget <= 0:
                print("Token budget must be greater than zero.")
                continue

            # Generate final context
            context, selected, total_tokens = build_context(
                query,
                token_budget
            )

            print("\n========== SELECTED MEMORIES ==========")

            if not selected:
                print("No relevant memories found.")

            else:

                for item in selected:

                    print("\nMemory:", item["memory"])
                    print("Importance:", item["importance"])
                    print("Similarity:", item["similarity"])
                    print("Priority:", item["priority"])

                print("\n========== FINAL CONTEXT ==========")
                print(context)

            print("\n========== CONTEXT SUMMARY ==========")
            print("Selected memories:", len(selected))
            print("Total tokens:", total_tokens)
            print("Token budget:", token_budget)
            print("Remaining budget:", token_budget - total_tokens)

        except ValueError:
            print("Please enter a valid token budget.")

        except Exception as e:
            print("Error:", e)


if __name__ == "__main__":
    main()

