import json
import os
import httpx 
import inspect  # ספריה חדשה שנוספה כדי לחקור פונקציות
from dotenv import load_dotenv  
from groq import Groq
from todo_service import get_tasks, add_task, update_task, delete_task

load_dotenv()

custom_http_client = httpx.Client(verify=False)

client = Groq(
    api_key=os.getenv("GROQ_API_KEY"),
    http_client=custom_http_client
)

MODEL_NAME = "llama-3.3-70b-versatile"
AVAILABLE_FUNCTIONS = {
    "get_tasks": get_tasks,
    "add_task": add_task,
    "update_task": update_task,
    "delete_task": delete_task,
}

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_tasks",
            "description": "Retrieve tasks from the system. Optionally filter by status.",
            "parameters": {
                "type": "object",
                "properties": {
                    "status": {"type": "string", "enum": ["todo", "in_progress", "done"]}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "add_task",
            "description": "Add a new task to the system.",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "The main title of the task"},
                    "description": {"type": "string", "description": "Detailed description"},
                    "task_type": {"type": "string"}
                },
                "required": ["title"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "update_task",
            "description": "Update the status of an existing task.",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_id": {"type": "integer"},
                    "status": {"type": "string", "enum": ["todo", "in_progress", "done"]}
                },
                "required": ["task_id", "status"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "delete_task",
            "description": "Delete a task by its ID.",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_id": {"type": "integer"}
                },
                "required": ["task_id"]
            }
        }
    }
]

def clean_args(func, args_dict):
    """
    פונקציית עזר המקבלת פונקציה ומילון פרמטרים מה-LLM,
    ומסננת החוצה פרמטרים (מפתחות) שהמודל 'הזה' ולא קיימים באמת בפונקציה.
    """
    # קבלת רשימת הארגומנטים החוקיים של הפונקציה
    sig = inspect.signature(func)
    valid_params = sig.parameters.keys()
    
    # בניית מילון חדש שמכיל רק את מה שחוקי
    cleaned = {k: v for k, v in args_dict.items() if k in valid_params}
    return cleaned

def agent(query: str) -> str:
    messages = [
        {
            "role": "system", 
            "content": "You are a helpful task management assistant. Use the provided functions to manage tasks. ALWAYS use proper JSON format for tool calls. DO NOT use XML tags or plain text for function arguments. NEVER invent arguments that are not in the tool parameters. ALWAYS reply to the user in fluent Hebrew."
        },
        {"role": "user", "content": query}
    ]

    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
            parallel_tool_calls=False 
        )
        
        response_message = response.choices[0].message
        
        if response_message.tool_calls:
            messages.append(response_message)
            
            for tool_call in response_message.tool_calls:
                function_name = tool_call.function.name
                
                try:
                    function_args = json.loads(tool_call.function.arguments)
                except json.JSONDecodeError:
                    function_args = {}
                
                function_to_call = AVAILABLE_FUNCTIONS.get(function_name)
                
                if function_to_call:
                    # שימוש בפונקציית הניקוי שלנו כדי לנטרל את ההזיות של המודל
                    safe_args = clean_args(function_to_call, function_args)
                    
                    # הרצת הפונקציה רק עם הפרמטרים החוקיים
                    function_result = function_to_call(**safe_args)
                    
                    messages.append({
                        "tool_call_id": tool_call.id,
                        "role": "tool",
                        "name": function_name,
                        "content": str(function_result),
                    })
            
            second_response = client.chat.completions.create(
                model=MODEL_NAME,
                messages=messages
            )
            return second_response.choices[0].message.content

        if response_message.content:
            return response_message.content
            
        return "שגיאה לא ידועה התרחשה, המודל לא החזיר תשובה."
        
    except Exception as e:
        return f"שגיאה בתקשורת מול שרתי Groq: {str(e)}"