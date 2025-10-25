from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_community.llms import Ollama
from dotenv import load_dotenv
import os
import uvicorn

# Load environment variables
load_dotenv()

os.environ["LANGCHAIN_TRACING_V2"] = "true"
os.environ["LANGCHAIN_API_KEY"] = os.getenv("LANGCHAIN_API_KEY")

# Initialize FastAPI
app = FastAPI(
    title="LangChain + Ollama API",
    description="A simple backend API for LangChain + Llama2 using FastAPI",
    version="1.0"
)

# Allow frontend connections (React app)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # or ["http://localhost:3000"]
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Define Pydantic model for request body
class AskRequest(BaseModel):
    question: str

# Define LangChain pipeline
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a helpful assistant. Please respond to the user queries."),
    ("user", "Question: {question}")
])

llm = Ollama(model="llama3")
output_parser = StrOutputParser()
chain = prompt | llm | output_parser

# API endpoint
@app.post("/ask")
async def ask_question(request: AskRequest):
    try:
        question = request.question.strip()
        if not question:
            return {"error": "Please provide a question"}

        # Get response from LangChain
        response = chain.invoke({"question": question})
        return {"response": response}

    except Exception as e:
        print("Error:", e)
        return {"error": str(e)}

# Run server
if __name__ == "__main__":
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
