"""Minimal terminal chat loop for testing the conversation with real people."""
import sys

from dotenv import load_dotenv

from .chat import ModelUnavailable, get_client, get_model, stream
from .prompts import build_system_prompt


def main() -> None:
    load_dotenv()
    client = get_client()
    model = get_model()
    system = build_system_prompt()
    history: list[dict] = []

    print(f"AI Saathi ({model}) — tell me about your work. Type 'quit' to exit.\n")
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
        print("\nAI Saathi: ", end="", flush=True)
        parts: list[str] = []
        try:
            for piece in stream(client, model, system, history):
                print(piece, end="", flush=True)
                parts.append(piece)
        except ModelUnavailable as error:
            print(f"\n\n{error}", file=sys.stderr)
            sys.exit(1)
        print("\n")
        history.append({"role": "assistant", "content": "".join(parts)})


if __name__ == "__main__":
    main()
