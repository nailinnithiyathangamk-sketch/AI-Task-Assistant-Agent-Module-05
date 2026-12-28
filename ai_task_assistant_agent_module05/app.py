import json, os
from datetime import datetime
from pathlib import Path
import streamlit as st
from dotenv import load_dotenv
from groq import Groq

load_dotenv()
DATA = Path("data"); DATA.mkdir(exist_ok=True)
TASKS = DATA / "tasks.json"; MEMORY = DATA / "memory.json"
st.set_page_config(page_title="AI Task Assistant Agent", page_icon="🤖")
st.title("🤖 AI Task Assistant Agent")
st.caption("A tool-using AI agent with task management and memory")

def read_json(path, default):
    try: return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default
    except Exception: return default
def write_json(path, value): path.write_text(json.dumps(value, indent=2), encoding="utf-8")

def add_task(title):
    items = read_json(TASKS, [])
    item = {"id": len(items)+1, "title": title, "status": "pending"}
    items.append(item); write_json(TASKS, items)
    return {"success": True, "task": item}
def list_tasks(): return read_json(TASKS, [])
def complete_task(task_id):
    items = read_json(TASKS, [])
    for item in items:
        if item["id"] == task_id:
            item["status"] = "completed"; write_json(TASKS, items)
            return {"success": True, "message": f"Completed: {item['title']}"}
    return {"success": False, "message": "Task ID not found"}
def calculate(expression):
    if not expression or any(c not in "0123456789+-*/(). % " for c in expression):
        return {"success": False, "message": "Only basic arithmetic is supported"}
    try: return {"success": True, "result": eval(expression, {"__builtins__": {}}, {})}
    except Exception: return {"success": False, "message": "Invalid calculation"}
def current_time(): return {"current_datetime": datetime.now().astimezone().isoformat(timespec="seconds")}

TOOLS = [
{"type":"function","function":{"name":"add_task","description":"Add a task to the user's task list","parameters":{"type":"object","properties":{"title":{"type":"string"}},"required":["title"]}}},
{"type":"function","function":{"name":"list_tasks","description":"List all saved tasks","parameters":{"type":"object","properties":{}}}},
{"type":"function","function":{"name":"complete_task","description":"Mark a task completed using its ID","parameters":{"type":"object","properties":{"task_id":{"type":"integer"}},"required":["task_id"]}}},
{"type":"function","function":{"name":"calculate","description":"Calculate a basic arithmetic expression","parameters":{"type":"object","properties":{"expression":{"type":"string"}},"required":["expression"]}}},
{"type":"function","function":{"name":"current_time","description":"Get current local date and time","parameters":{"type":"object","properties":{}}}}
]
def call_tool(name, args):
    funcs = {"add_task":lambda:add_task(args["title"]), "list_tasks":list_tasks,
             "complete_task":lambda:complete_task(int(args["task_id"])),
             "calculate":lambda:calculate(args["expression"]), "current_time":current_time}
    return funcs[name]() if name in funcs else {"success":False,"message":"Unknown tool"}

def ask_agent(prompt, api_key, history):
    client = Groq(api_key=api_key)
    memory = read_json(MEMORY, [])
    messages = [{"role":"system","content":
      "You are a helpful AI Task Assistant. Understand the request, decide whether to use a tool, "
      "call tools when needed, inspect results, then respond. Never claim an action succeeded unless "
      "the tool confirms it. Ask when a task ID is ambiguous. Do not perform destructive actions. "
      "Keep answers concise. Recent notes: "+json.dumps(memory[-6:])}] + history + [{"role":"user","content":prompt}]
    for _ in range(5):
        res = client.chat.completions.create(model="llama-3.3-70b-versatile", messages=messages,
             tools=TOOLS, tool_choice="auto", temperature=0.2)
        msg = res.choices[0].message
        if not msg.tool_calls:
            answer = msg.content or "I could not generate a response."
            memory.append({"time":datetime.now().isoformat(timespec="seconds"),"user":prompt,"assistant":answer})
            write_json(MEMORY, memory[-25:])
            return answer
        messages.append({"role":"assistant","content":msg.content,"tool_calls":[
          {"id":c.id,"type":"function","function":{"name":c.function.name,"arguments":c.function.arguments}}
          for c in msg.tool_calls]})
        for c in msg.tool_calls:
            try: result = call_tool(c.function.name, json.loads(c.function.arguments or "{}"))
            except Exception as e: result = {"success":False,"message":str(e)}
            messages.append({"role":"tool","tool_call_id":c.id,"content":json.dumps(result)})
    return "I reached the tool-call limit. Please split the request into smaller steps."

with st.sidebar:
    key = st.text_input("Groq API key", value=os.getenv("GROQ_API_KEY",""), type="password")
    st.caption("Create a key at https://console.groq.com/keys. Keep it private.")
    if st.button("Clear chat"): st.session_state.chat=[]; st.rerun()
if "chat" not in st.session_state: st.session_state.chat=[]
for m in st.session_state.chat:
    with st.chat_message(m["role"]): st.markdown(m["content"])
prompt = st.chat_input("Try: Add a task to study Python, then show my tasks")
if prompt:
    st.session_state.chat.append({"role":"user","content":prompt})
    with st.chat_message("user"): st.markdown(prompt)
    with st.chat_message("assistant"):
        if not key: answer="Please enter your Groq API key in the sidebar."
        else:
            with st.spinner("Agent is thinking and using tools..."):
                answer=ask_agent(prompt,key,st.session_state.chat[:-1][-10:])
        st.markdown(answer)
    st.session_state.chat.append({"role":"assistant","content":answer})
with st.expander("View saved tasks"): st.json(list_tasks())
