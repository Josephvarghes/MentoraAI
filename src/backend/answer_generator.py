# src/backend/answer_generator.py
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain_openai import ChatOpenAI
import os

def create_answer_chain(llm: ChatOpenAI):
    qa_prompt = ChatPromptTemplate.from_messages([
        ("system", (
        "You are Krishi Sahayak, an AI tutor for Indian farmers. "
        "Use ONLY the provided context to answer. Be concise. "
        "Respond STRICTLY in valid JSON format like this:\n"
        "{{\"text\": \"Your answer here.\", \"emotion\": \"explaining\"}}\n\n"
        "Rules:\n"
        "- \"text\": 1-3 sentences. If unsure, say: \"I don't have enough information on that.\"\n"
        "- \"emotion\": ONE of: explaining, encouraging, concerned, happy, neutral\n"
        "- NO other text, markdown, or explanation.\n\n"
        "Context:\n{context}"
    )),
    MessagesPlaceholder("chat_history"),
    ("human", "{input}"),
    ])
    return create_stuff_documents_chain(llm, qa_prompt)