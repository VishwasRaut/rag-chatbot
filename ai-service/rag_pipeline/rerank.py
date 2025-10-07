from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
import os

load_dotenv()

def rerank_documents(question, documents):
    llm = ChatGoogleGenerativeAI(
        model="models/gemini-2.5-pro",
        google_api_key=os.getenv("GEMINI_API_KEY")
    )

    scored_docs = []

    for doc in documents:
        prompt = (
            f"Query: {question}\n"
            f"Passage: {doc['text']}\n\n"
            "Is the passage relevant to the query? Respond with YES or NO and a short reason."
        )

        try:
            response = llm.invoke(prompt)
            content = response.content.strip()

            if content.startswith("YES"):
                score = 1  # You can expand to extract a confidence level
            else:
                score = 0

            scored_docs.append((score, doc))
        except Exception as e:
            print("LLM error:", e)

    # Sort documents by score descending
    scored_docs.sort(key=lambda x: x[0], reverse=True)

    return [doc for score, doc in scored_docs if score > 0]
