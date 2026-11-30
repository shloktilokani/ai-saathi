"""Minimal terminal chat loop for testing the conversation with real people."""
from anthropic import Anthropic
from dotenv import load_dotenv

from .chat import get_model, send
from .prompts import build_system_prompt


def main() -> None:
    load_dotenv()
    client = Anthropic()
    model = get_model()
    system = build_system_prompt()
    history: list[dict] = []

    print("AI Helper — tell me about your work. Type 'quit' to exit.\n")
    while True:
        try:
            user = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if user.lower() in {"quit", "exit"}:
            break
        if not user:
            continue
        history.append({"role": "user", "content": user})
        text = send(client, model, system, history)
        history.append({"role": "assistant", "content": text})
        print(f"\nAI Helper: {text}\n")


if __name__ == "__main__":
    main()
