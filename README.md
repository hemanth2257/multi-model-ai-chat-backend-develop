# Multi-model AI Chat Backend (Week 02)

A beginner-friendly command-line chat backend with a provider selector, normalized
responses, separate conversation histories, credential checks, and simulated
asynchronous streaming.

## 1. Requirements

- Python 3.9 or newer
- No package is needed for the mock provider or tests.
- Optional real providers:
  - `pip install openai`
  - `pip install google-genai`

## 2. Run the project

Open a terminal in this `week-02` folder:

```bash
python -m chat_backend.cli
```

Choose `mock` to test without an API key. Type a message and then `/exit`.

For OpenAI, set `OPENAI_API_KEY` in your terminal before running. For Gemini,
set `GEMINI_API_KEY`. Do not paste API keys into source code, screenshots,
GitHub, or this README.

Windows PowerShell examples:

```powershell
$env:OPENAI_API_KEY="your-key"
python -m chat_backend.cli
```

```powershell
$env:GEMINI_API_KEY="your-key"
python -m chat_backend.cli
```

The app checks credentials locally before making a provider network call. If
credentials are missing, it prints a clear local configuration error.

## 3. Architecture and API-key boundary

```mermaid
flowchart LR
    U[User / CLI client] -->|message + selected provider| S[Application server / Python backend]
    S -->|provider request| P[OpenAI or Gemini API]
    P -->|response| S
    S -->|normalized result| U
    K[(Server environment variable / secret store)] --> S
```

**The API key belongs on the application server**, in an environment variable
or secret manager. The client/CLI should never contain or expose the key. In
this local learning project, the Python backend acts as the application server.

## 4. What is implemented?

1. Interactive CLI with `mock`, `openai`, and `gemini` provider choices.
2. Unknown provider names are rejected; there is no silent fallback.
3. Provider responses are normalized to `provider`, `text`, and `status`.
4. Empty input is handled in the CLI; empty provider output is represented with
   `status="empty"`.
5. OpenAI/Gemini credentials are checked before SDK/network use.
6. Two `Conversation` objects maintain independent message lists.
7. Async generator emits three chunks; collector joins them and reports an
   interrupted stream with `ConnectionError`.
8. Provider failures are displayed to the CLI user rather than crashing the
   interactive loop.

## 5. Fixtures and expected UI behavior

| Fixture | Input / condition | UI response |
|---|---|---|
| Valid text | Provider returns `"  Hello there  "` | `Assistant: Hello there` |
| Empty text | Provider returns whitespace only | `Assistant: The provider returned an empty response.` |
| Exception | Provider raises `fixture provider failure` | `Assistant: Request failed: fixture provider failure` |

These are test fixtures, not claims that a live commercial API was called.

## 6. Run tests

From this folder:

```bash
python -m unittest discover -s tests -v
```

The tests use local fixtures and do not require API credentials or internet access.
The actual test results are recorded in `evaluation.csv`. Re-run the command after
changing code and update the evaluation table with the new results.

## 7. Key observations

- A provider selector should validate names explicitly to avoid accidentally
  routing a request to the wrong service.
- Credential checks should happen before constructing a network client.
- Normalizing provider outputs gives the CLI one consistent response format,
  even when providers return different response objects.
- Separate conversation instances prevent one user's chat history from leaking
  into another conversation.

## 8. Suggested GitHub submission

Create a repository, for example `multi-model-ai-chat-backend`, and upload this
entire `week-02` folder. Ensure `evaluation.csv`, `README.md`, source files,
tests, and sample outputs are included. Do not upload API keys.
