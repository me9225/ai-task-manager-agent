from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from agent_service import agent

# יצירת מופע של שרת FastAPI
app = FastAPI(title="Task Manager Agent API", version="1.0")

# הגדרת CORS (Cross-Origin Resource Sharing)
# מאפשר לאפליקציית לקוח (כמו React) שרצה על פורט אחר לפנות לשרת זה
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # בסביבת ייצור יש להגדיר דומיינים ספציפיים
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# הגדרת מודלים עבור הבקשה והתשובה של ה-API
class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    reply: str

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    """
    נקודת קצה (Endpoint) המקבלת הודעת טקסט מהמשתמש,
    שולחת אותה לסוכן (Agent) ומחזירה את התשובה.
    """
    # קריאה לסוכן והמתנה לתשובה
    agent_reply = agent(request.message)
    
    # החזרת התשובה ללקוח בפורמט JSON
    return ChatResponse(reply=agent_reply)

# הערה: להרצת השרת יש להקליד בשורת הפקודה (בסביבה הוירטואלית):
# uvicorn main:app --reload