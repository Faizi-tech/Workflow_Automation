import os
import json
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables
load_dotenv()

# Configure Google Gemini API
API_KEY = os.getenv("GEMINI_API_KEY")
if API_KEY:
    genai.configure(api_key=API_KEY)

class TicketRequest(BaseModel):
    ticket_text: str = Field(..., description="The raw text of the customer support ticket.")

class TicketResponse(BaseModel):
    category: str = Field(..., description="E.g., Billing, Tech Support, Sales, General Inquiry")
    priority: str = Field(..., description="E.g., Low, Medium, High, Critical")
    sentiment: str = Field(..., description="E.g., Positive, Neutral, Negative, Angry")
    summary: str = Field(..., description="A one-sentence summary of the issue.")

app = FastAPI(
    title="Calder AI Workflow Automation",
    description="API for processing and automating business workflows.",
    version="1.0.0"
)

@app.get("/")
async def root():
    return {"message": "Welcome to the Calder AI Workflow Automation API"}

@app.get("/health")
async def health_check():
    return {"status": "active", "system": "healthy"}

@app.post("/api/process-ticket", response_model=TicketResponse)
async def process_ticket(request: TicketRequest):
    """
    Receives a raw support ticket, processes it via AI, and returns structured data.
    """
    if not API_KEY:
        raise HTTPException(status_code=500, detail="API key not configured.")
    
    try:
        # Initialize the model
        model = genai.GenerativeModel("gemini-1.5-flash")
        
        # Define the prompt strictly requesting JSON output
        prompt = f"""
        Analyze the following customer support ticket and extract the required information.
        
        Ticket Text: "{request.ticket_text}"
        
        Respond strictly with a JSON object matching this schema:
        {{
            "category": "Billing, Tech Support, Sales, or General Inquiry",
            "priority": "Low, Medium, High, or Critical",
            "sentiment": "Positive, Neutral, Negative, or Angry",
            "summary": "A concise one-sentence summary of the issue"
        }}
        """
        
        # Call the API, forcing a JSON response format
        response = model.generate_content(
            prompt,
            generation_config={"response_mime_type": "application/json"}
        )
        
        # Parse the JSON string into a Python dictionary
        result_dict = json.loads(response.text)
        
        # Return structured data using the Pydantic model
        return TicketResponse(**result_dict)
        
    except Exception as e:
        # Error handling mechanism as required by the assessment guidelines
        raise HTTPException(status_code=500, detail=str(e))
