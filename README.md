# Python AI Agent

A terminal assistant that runs Qwen 3 8B locally through Ollama. It streams replies, remembers the current conversation, and can look up company policies in a folder of text files.

**Try asking** “How much maternity leave does Zorvex offer?”

> Zorvex offers 26 weeks of paid maternity leave. (leave_policy.txt #3)

The citation points to the fourth section of [the sample leave policy](knowledge_base/leave_policy.txt). Section numbers start at zero.

## Quick start

Install [Ollama](https://ollama.com/download) and Python 3.10 or newer. The commands below use a macOS or Linux terminal.

1. Start Ollama if it isn't already running. Leave this terminal open.

   ```sh
   ollama serve
   ```

2. In another terminal, download both models.

   ```sh
   ollama pull qwen3:8b
   ollama pull nomic-embed-text
   ```

3. Clone the project and install the dependencies.

   ```sh
   git clone https://github.com/AbdullaTech06/python-ai-agent.git
   cd python-ai-agent
   python3 -m venv .venv
   source .venv/bin/activate
   python -m pip install -r requirements.txt
   cp -n .env.example .env
   python simple_ai_assistant.py
   ```

On later runs, activate your environment and run `python simple_ai_assistant.py` from the project root. If you already use `.venv-mac`, activate it with `source .venv-mac/bin/activate`.

## Using the agent

| Try asking | What happens |
| --- | --- |
| Explain a Python list in one sentence. | Qwen streams a direct answer. |
| Show me an example of that. | The agent sends earlier turns from this session with your question. |
| What time is it? | A Python function reads the computer's local clock. |
| What's the weather in Pune? | The weather tool sends the city name to [wttr.in](https://wttr.in). This requires internet access. |
| How many sick days do I get? | The agent searches the sample policies and cites the matching passage. |

The default home city is Hyderabad. Change `get_user_city()` in [tools.py](tools.py) to customize it. Press **Ctrl+C** during a reply to cancel that turn. Type `exit` to end the session. Completed turns are saved locally as plain-text JSON, including tool results. On startup, enter `y` to continue your latest chat. Use `/chats` to list chats, `/resume` to pick one, or `/new` to start fresh.

The full transcript stays on disk. Each model request includes the current turn and up to seven earlier turns, dropping older turns when the combined history exceeds roughly 8,000 characters. The current turn stays intact even if it exceeds that budget. This is a character estimate, not a token guarantee.

## Architecture

```mermaid
flowchart TD
    CLI[Terminal] -->|Prompt and session history| Q[Qwen 3 8B via Ollama]
    Q -->|Streamed answer| CLI
    Q -->|Function call| T[Python tool dispatcher]
    T --> L[Local clock or home city]
    T --> W[Weather via wttr.in]
    T --> R[Knowledge base search]
    D[Text files] --> C[Split into sections]
    C --> E[nomic-embed-text]
    E --> V[Local JSON vector cache]
    R --> F[Embed query with nomic-embed-text]
    F --> S[Rank by cosine similarity]
    V --> S
    S -->|Top two passages and sources| Q
    L --> Q
    W --> Q
```

[The chat loop](simple_ai_assistant.py) assembles streamed function calls, runs the requested tools, and sends their results back to Qwen. Each turn allows up to five model requests.

### Retrieval-augmented generation (RAG)

Add UTF-8 `.txt` files to [knowledge_base/](knowledge_base/). Separate sections with blank lines and give each section a descriptive heading.

On each search, [rag.py](rag.py) checks the current sections against the local vector cache. It embeds new or changed text, reuses vectors for unchanged text from the same embedding model, and drops deleted sections. The first search can take longer while the cache is built.

The search tool returns the two highest-ranked sections. The prompt asks Qwen to cite its sources and say when the answer is missing. Check the cited text before relying on a policy answer.

## Configuration

Copy [.env.example](.env.example) to `.env` and restart the assistant after changing settings.

| Variable | Purpose |
| --- | --- |
| `BASE_URL` | Ollama's local OpenAI-compatible endpoint at `http://127.0.0.1:11434/v1` |
| `API_KEY` | The local client accepts `ollama` as a placeholder. No OpenAI account is needed. |
| `MODEL` | Chat model with tool support, initially `qwen3:8b` |
| `EMBED_MODEL` | Embedding model, initially `nomic-embed-text` |
| `KB_FOLDER` | Folder containing the source documents |
| `VECTOR_STORE_FILE` | Generated JSON file containing document text and vectors |
| `CHAT_FOLDER` | Defaults to `chat_history/`, ignored by Git. If you change this path, keep it outside the repository or ignore it too. |
| `DEBUG` | Set to `True` with a capital T to print tool arguments, results, and retrieval scores. |

Keep private documents outside the tracked sample folder. The cache and debug output can contain full passages. The default cache path and `.env` are ignored by Git.

If a connection fails, check that Ollama is running and run `ollama list` to confirm both model names match your settings.

## Examples and credits

[code_snippets/](code_snippets/) contains standalone experiments with streaming, embeddings, and search. Some examples require extra packages. The sample knowledge base comes from [MAZHARMIK/python-ai-agent-ollama](https://github.com/MAZHARMIK/python-ai-agent-ollama/tree/main/knowledge_base).
