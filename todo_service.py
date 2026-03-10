from typing import List, Optional, Dict, Any
from models import Task, TaskStatus

# מסד נתונים בזיכרון (In-Memory Database)
TASKS_DB: List[Task] = []
CURRENT_ID: int = 1

def get_tasks(status: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    שולף את כל המשימות. ניתן לסנן לפי סטטוס מסוים.
    """
    filtered_tasks = TASKS_DB
    if status:
        filtered_tasks = [t for t in TASKS_DB if t.status.value == status]
    
    # מחזיר רשימה של מילונים כדי שה-Agent יוכל לקרוא את זה בקלות
    return [task.model_dump() for task in filtered_tasks]

def add_task(title: str, description: Optional[str] = None, task_type: Optional[str] = None) -> str:
    """
    מוסיף משימה חדשה למערך ומחזיר הודעת אישור עם המזהה (ID).
    """
    global CURRENT_ID
    new_task = Task(
        id=CURRENT_ID,
        title=title,
        description=description,
        task_type=task_type
    )
    TASKS_DB.append(new_task)
    CURRENT_ID += 1
    return f"Task successfully added. Task ID is {new_task.id}."

def update_task(task_id: int, status: str) -> str:
    """
    מעדכן סטטוס של משימה קיימת לפי מזהה (ID).
    """
    for task in TASKS_DB:
        if task.id == task_id:
            try:
                task.status = TaskStatus(status)
                return f"Task {task_id} status updated to '{status}'."
            except ValueError:
                return f"Error: '{status}' is not a valid status."
    
    return f"Error: Task with ID {task_id} was not found."

def delete_task(task_id: int) -> str:
    """
    מוחק משימה מהמערך לפי מזהה (ID).
    """
    global TASKS_DB
    initial_count = len(TASKS_DB)
    
    # שמירת כל המשימות למעט זו שצריך למחוק
    TASKS_DB = [task for task in TASKS_DB if task.id != task_id]
    
    if len(TASKS_DB) < initial_count:
        return f"Task {task_id} was successfully deleted."
    
    return f"Error: Task with ID {task_id} was not found."