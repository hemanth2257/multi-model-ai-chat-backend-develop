"""Provider-independent chat logic and normalized response handling."""
from dataclasses import dataclass, field
from typing import List, Optional


class ConfigurationError(RuntimeError):
    """Raised for missing or invalid local provider configuration."""


class ProviderError(RuntimeError):
    """Raised when a provider cannot return a usable response."""


@dataclass
class ChatResult:
    provider: str
    text: str
    status: str = "ok"

    def normalized(self):
        return {
            "provider": self.provider,
            "text": self.text.strip(),
            "status": self.status,
        }


@dataclass
class Conversation:
    """Each instance owns its own message history."""
    messages: List[dict] = field(default_factory=list)

    def add(self, role: str, content: str):
        self.messages.append({"role": role, "content": content})


def validate_provider(name: str) -> str:
    provider = (name or "").strip().lower()
    if provider not in {"mock", "openai", "gemini"}:
        raise ValueError(
            f"Unknown provider '{name}'. Choose: mock, openai, gemini."
        )
    return provider


def normalize_response(provider: str, raw_text: Optional[str]) -> ChatResult:
    if raw_text is None or not str(raw_text).strip():
        return ChatResult(provider=provider, text="", status="empty")
    return ChatResult(provider=provider, text=str(raw_text).strip())


def check_credentials(provider: str, environ=None):
    """Validate local configuration before any SDK/network operation."""
    import os
    env = os.environ if environ is None else environ
    if provider == "openai" and not env.get("OPENAI_API_KEY"):
        raise ConfigurationError(
            "OPENAI_API_KEY is missing. Set it locally before using OpenAI."
        )
    if provider == "gemini" and not env.get("GEMINI_API_KEY"):
        raise ConfigurationError(
            "GEMINI_API_KEY is missing. Set it locally before using Gemini."
        )


class MockProvider:
    name = "mock"

    def reply(self, messages):
        prompt = messages[-1]["content"]
        return f"Mock reply: {prompt}"


class OpenAIProvider:
    name = "openai"

    def reply(self, messages):
        check_credentials(self.name)
        try:
            from openai import OpenAI
        except ImportError as exc:
            raise ProviderError("Install the optional 'openai' package.") from exc
        # The key is read by the SDK from the server-side environment.
        client = OpenAI()
        response = client.chat.completions.create(
            model="gpt-4o-mini", messages=messages
        )
        return response.choices[0].message.content or ""


class GeminiProvider:
    name = "gemini"

    def reply(self, messages):
        check_credentials(self.name)
        try:
            from google import genai
        except ImportError as exc:
            raise ProviderError(
                "Install the optional 'google-genai' package."
            ) from exc
        client = genai.Client(api_key=__import__("os").environ["GEMINI_API_KEY"])
        prompt = "\n".join(
            f"{m['role']}: {m['content']}" for m in messages
        )
        response = client.models.generate_content(
            model="gemini-2.0-flash", contents=prompt
        )
        return response.text or ""


def create_provider(name: str):
    provider = validate_provider(name)
    return {
        "mock": MockProvider,
        "openai": OpenAIProvider,
        "gemini": GeminiProvider,
    }[provider]()
