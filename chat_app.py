
from conversation_manager import save_conversation
from context_manager import build_context
from ai_model import generate_ai_response


def main():

    print("=" * 55)
    print("       ADAPTIVE CONTEXT MANAGEMENT SYSTEM")
    print("       Real AI + Long-Term Memory")
    print("=" * 55)

    print("\nYou can start chatting now.")
    print("Type 'exit' to stop the conversation.")

    while True:

        query = input("\nYou: ").strip()

        if not query:
            print("Please enter a message.")
            continue

        if query.lower() == "exit":
            print("\nChat ended. Thank you!")
            break

        try:

            # Step 1: Retrieve and select relevant memories
            context, selected, total_tokens = build_context(
                query,
                token_budget=100
            )

            print("\n--- Retrieved Context ---")

            if context:
                print(context)
            else:
                print("No relevant memories found.")

            print("Tokens used:", total_tokens)

            # Step 2: Generate a real AI response
            print("\nGenerating AI response...")

            response = generate_ai_response(
                query,
                context
            )

            print("\nAI:", response)

            # Step 3: Save conversation and extract memories
            save_conversation(query, response)

        except Exception as e:
            print("\nError:", e)


if __name__ == "__main__":
    main()
