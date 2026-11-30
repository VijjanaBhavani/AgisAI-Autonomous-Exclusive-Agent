from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

llm = ChatGoogleGenerativeAI(model="gemini-3.8-flash")

response = llm.invoke(
    "Nenu B.Tech 2nd year AIML student ni. Naa AgisAI project ki oka 1-line cool welcome message cheppu!"
)
print("\nAgisAI Response:\n", response.content)