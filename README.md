# Simple AI Assistant

A lightweight, command-line AI assistant built in Python using the OpenAI API. This project demonstrates how to implement a continuous chat loop with robust function-calling (tool use) capabilities, allowing the assistant to fetch real-time data to answer user queries.

## Features

* **Interactive CLI:** A continuous conversation loop that remains active until the user exits.
* **Function Calling (Tools):** The assistant can autonomously decide to use built-in tools to gather information before responding. 
* **Current Tools Included:**
  * `get_current_time`: Fetches the current local date and time.
  * `get_city_weather`: Retrieves real-time weather for any city using `wttr.in`.
  * `get_user_city`: Identifies the user's default location (currently set to Hyderabad).
* **Multi-step Execution:** Supports up to 5 iterative tool calls per query to handle complex requests while preventing infinite loops.
* **Custom LLM Support:** Easily configure the base URL to connect to local models (like Ollama or LM Studio) or other OpenAI-compatible APIs.

## How It Works

This application connects to a Large Language Model (LLM) and extends its capabilities using **Function Calling** (Tool Use). Instead of just answering based on pre-trained data, the assistant executes local Python code to fetch real-time information before replying.

### 1. The Core Engine (`simple_ai_assistant.py`)
This file acts as the brain and the orchestrator of the application. 

* **Environment Setup:** It uses `python-dotenv` to load the API key, Base URL, and Model Name from a `.env` file securely. 
* **Conversation Memory:** It maintains a `messages` list acting as the assistant's memory. Every user input, assistant reply, and tool output is appended here so the LLM retains context.
* **The Multi-Step Tool Loop (ReAct Pattern):** When a question is asked, the assistant enters a `MAX_STEPS = 5` loop:
  1. It evaluates the conversation and available tools to decide the next action.
  2. If real-world data is needed, it issues a **tool call request**.
  3. The script intercepts this, runs the requested Python function, and appends the result to the `messages` list.
  4. It sends this updated context back to the LLM to generate the final human-readable response. 

### 2. The Tool Set (`tools.py`)
This file defines what the assistant is capable of doing.

* **The Python Functions:** Standard Python functions (`get_current_time`, `get_city_weather`, `get_user_city`) handle the actual logic, like making HTTP requests to `wttr.in`.
* **The `TOOLS` Schema:** A JSON schema describes each function, its purpose, and required arguments. This schema is passed to the LLM on every API call so it knows what tools are available.
* **The Execution Dispatcher (`run_tool`):** Maps the LLM's tool request to the actual Python function, parses the arguments safely, executes the function, and returns the output. A `try/except` block ensures API failures do not crash the application.

### 3. Example Workflow
If you type: *"What is the weather like in my city right now?"*

1. The LLM receives the prompt, realizes it doesn't know your city, and calls `get_user_city()`.
2. The script executes the tool and returns `"Hyderabad"`.
3. The LLM reads "Hyderabad", realizes it needs the weather, and calls `get_city_weather(city="Hyderabad")`.
4. The script fetches the data from `wttr.in/Hyderabad` and returns the weather text.
5. The LLM reads the weather text and generates the final response: *"It is currently 32°C and sunny in Hyderabad."*

## macOS setup with Ollama

### Run the assistant

If Ollama isn't already running, run `ollama serve` in Terminal and leave it open. In a second tab, run these commands from the project folder.

```sh
source .venv-mac/bin/activate
python simple_ai_assistant.py
```

Type `exit` to quit the assistant. Press Control-C in the first tab to stop Ollama. Chat runs locally. Weather requests send the requested city to wttr.in.

### First-time installation

For a fresh installation with Homebrew, run these commands from the project folder.

```sh
brew install ollama python@3.15
python3.15 -m venv .venv-mac
.venv-mac/bin/python -m pip install -r requirements.txt
ollama serve
```

Leave that terminal open. In another terminal, run `ollama pull llama3.2:3b`. Once the download finishes you can stop the first terminal with Control-C.

Create a file named `.env` in the project folder with these settings. The placeholder API key lets the OpenAI Python client connect to Ollama.

```ini
BASE_URL=http://127.0.0.1:11434/v1
API_KEY=ollama
MODEL=llama3.2:3b
```

For a different tool-capable model, pull it with Ollama and update `MODEL` to match its name in `ollama list`. If you already have a server running, you can run the chat directly with `.venv-mac/bin/python simple_ai_assistant.py`.
