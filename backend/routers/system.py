from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from models import database, schemas

router = APIRouter()

@router.get("/logs")
def get_agent_logs(db: Session = Depends(database.get_db)):
    return db.query(schemas.AgentLog).order_by(schemas.AgentLog.timestamp.desc()).limit(50).all()

@router.get("/kpis")
def get_kpis(db: Session = Depends(database.get_db)):
    total_patients = db.query(schemas.Patient).count()
    active_emergencies = db.query(schemas.Patient).filter(schemas.Patient.priority == "Emergency").count()
    doctors_avail = db.query(schemas.Doctor).filter(schemas.Doctor.status == "Available").count()
    beds_occupied = db.query(schemas.Bed).filter(schemas.Bed.status == "Occupied").count()
    
    return {
        "total_patients": total_patients,
        "active_emergencies": active_emergencies,
        "avg_wait_time": "15 mins",
        "doctors_available": doctors_avail,
        "beds_occupied": beds_occupied
    }

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import os

# Import LangChain Groq components
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage

router = APIRouter()

# Define the request body structure
class ChatRequest(BaseModel):
    message: str

@router.post("/chat")
async def chat_with_ai(request: ChatRequest):
    groq_api_key = os.getenv("GROQ_API_KEY")
    if not groq_api_key:
        raise HTTPException(status_code=500, detail="GROQ_API_KEY is not set.")

    try:
        # Initialize the Groq model (llama3 or mixtral)
        chat = ChatGroq(temperature=0.7, groq_api_key=groq_api_key, model_name="llama3-8b-8192")
        
        # Give the AI a persona
        messages = [
            SystemMessage(content="You are a helpful and professional hospital management AI assistant for MediFlow, designed to help coordinators and doctors understand system statuses and manage patients."),
            HumanMessage(content=request.message)
        ]
        
        response = chat.invoke(messages)
        return {"response": response.content}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
