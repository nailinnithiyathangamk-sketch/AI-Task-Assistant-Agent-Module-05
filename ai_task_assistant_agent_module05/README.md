# AI Task Assistant Agent

A beginner-friendly Module 05 project demonstrating AI agents, state management, function calling, tools, automation, and memory.

## Features
- Understands user requests and decides whether a tool is needed.
- Uses Groq Llama 3.3 function calling.
- Adds, lists, and completes tasks.
- Calculates basic arithmetic.
- Retrieves current local date and time.
- Saves task state and short conversation notes in local JSON files.
- Streamlit chat interface with a limited tool-call loop.

## Workflow
User Request -> Understand Task -> Decide Action -> Choose Tool -> Process Result -> Respond

## Technologies
Python, Streamlit, Groq API, Llama 3.3, function calling, JSON local storage.

## Run locally
1. Install Python 3.10 or newer.
2. Clone the repository:
   `git clone https://github.com/YOUR-USERNAME/ai-task-assistant-agent.git`
3. Enter the folder:
   `cd ai-task-assistant-agent`
4. Create a virtual environment:
   `python -m venv .venv`
5. Activate it:
   - Windows: `.venv\\Scripts\\activate`
   - macOS/Linux: `source .venv/bin/activate`
6. Install packages: `pip install -r requirements.txt`
7. Get a Groq API key from https://console.groq.com/keys.
8. Run: `streamlit run app.py`
9. Paste the API key in the sidebar and start chatting.

## Example prompts
- Add a task to revise Python.
- Show my tasks.
- Mark task 1 as completed.
- Calculate (25 * 4) + 10.
- What is the current date and time?

## Safety and limitations
- The agent can only use tools explicitly defined in the code.
- Tool execution is limited to five cycles per request.
- The calculator accepts basic arithmetic only.
- Task and memory files are local educational storage, not a secure multi-user database.
- Verify important results; models can misunderstand instructions.
- Never upload API keys, passwords, or confidential information.
- This is an educational prototype, not a production-ready autonomous agent.
