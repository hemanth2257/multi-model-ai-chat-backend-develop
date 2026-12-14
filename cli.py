"""Interactive command-line chat."""
from .core import (
    ConfigurationError, Conversation, ProviderError,
    create_provider, normalize_response,
)


def main():
    print("Multi-model AI Chat Backend")
    print("Providers: mock, openai, gemini")
    provider_name = input("Choose provider [mock]: ").strip() or "mock"

    try:
        provider = create_provider(provider_name)
        # For commercial providers, check credentials before the first API call.
        if provider.name in {"openai", "gemini"}:
            from .core import check_credentials
            check_credentials(provider.name)
    except (ValueError, ConfigurationError) as exc:
        print(f"Local configuration error: {exc}")
        return

    conversation = Conversation()
    print("Type /exit to quit.")
    while True:
        try:
            message = input("You: ")
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break
        if message.strip().lower() in {"/exit", "exit", "quit"}:
            print("Goodbye!")
            break
        if not message.strip():
            print("Assistant: Please enter a non-empty message.")
            continue

        conversation.add("user", message)
        try:
            raw = provider.reply(conversation.messages)
            result = normalize_response(provider.name, raw)
            if result.status == "empty":
                print("Assistant: The provider returned an empty response.")
            else:
                print(f"Assistant: {result.text}")
                conversation.add("assistant", result.text)
        except (ConfigurationError, ProviderError, Exception) as exc:
            # Provider/API errors are shown to the user; they do not crash the CLI.
            print(f"Assistant: Request failed: {exc}")


if __name__ == "__main__":
    main()
