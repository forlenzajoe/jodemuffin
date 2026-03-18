#!/usr/bin/env python3
"""
Claude Remote Control — interactive CLI chat with streaming and multi-turn memory.
"""

import os
import sys
import anthropic

MODEL = "claude-opus-4-6"
MAX_TOKENS = 64000


def stream_response(client: anthropic.Anthropic, messages: list) -> str:
    """Stream a response from Claude and return the full text."""
    full_text = ""
    with client.messages.stream(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        thinking={"type": "adaptive"},
        messages=messages,
    ) as stream:
        for event in stream:
            if (
                event.type == "content_block_delta"
                and event.delta.type == "text_delta"
            ):
                chunk = event.delta.text
                print(chunk, end="", flush=True)
                full_text += chunk
        final = stream.get_final_message()

    print()  # newline after streamed response
    return full_text, final.content


def main():
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("Error: ANTHROPIC_API_KEY environment variable is not set.", file=sys.stderr)
        sys.exit(1)

    client = anthropic.Anthropic(api_key=api_key)
    messages = []

    print(f"Claude Remote Control  (model: {MODEL})")
    print("Type your message and press Enter. Use Ctrl+C or type 'exit' to quit.\n")

    while True:
        try:
            user_input = input("You: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye.")
            break

        if not user_input:
            continue
        if user_input.lower() in {"exit", "quit", "bye"}:
            print("Goodbye.")
            break

        messages.append({"role": "user", "content": user_input})

        print("Claude: ", end="", flush=True)
        try:
            text, content_blocks = stream_response(client, messages)
        except anthropic.APIError as e:
            print(f"\nAPI error: {e}", file=sys.stderr)
            messages.pop()  # remove the failed user message
            continue

        # Append assistant turn — preserve full content blocks for thinking support
        messages.append({"role": "assistant", "content": content_blocks})


if __name__ == "__main__":
    main()
