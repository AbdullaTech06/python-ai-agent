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

### 1. The Core Engine (`main.py`)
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
2. The script executes the tool and returns `"Hydrabad"`.
3. The LLM reads "Hydrabad", realizes it needs the weather, and calls `get_city_weather(city="Hydrabad")`.
4. The script fetches the data from `wttr.in/Hydrabad` and returns the weather text.
5. The LLM reads the weather text and generates the final response: *"It is currently 32°C and sunny in Hyderabad."*

## Prerequisites

* Python 3.7+
* An OpenAI API key (or a local equivalent)

## Installation

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/AbdullaTech06/simple-ai-assistant.git](https://github.com/AbdullaTech06/simple-ai-assistant.git)
   cd simple-ai-assistant
   ```

2. **Install dependencies:**
   ```bash
   pip install openai python-dotenv requests
   ```
   *(Note: Ensure you have the `Utilities/utilities.py` file containing the `log` function as referenced in the code, or replace `log` with standard `print` statements).*

3. **Configure Environment Variables:**
   Create a `.env` file in the root directory and add your configuration:
   ```ini
   API_KEY=your_api_key_here
   BASE_URL=[https://api.openai.com/v1](https://api.openai.com/v1)  # Or your custom local URL
   MODEL=gpt-4o-mini                   # Or your preferred model
   ```

## Usage

Run the main script to start the assistant:

```bash
python main.py
```

* **Chat:** Type your message at the `Abdulla :` prompt and press Enter.
* **Exit:** Type `exit`, `quit`, `bye`, or `goodbye` to end the session.

## Project Structure

* `main.py`: Contains the primary chat loop, API client initialization, and multi-step tool execution logic.
* `tools.py`: Defines the available functions, the JSON schema required by the OpenAI API, and the execution handler (`run_tool`).
