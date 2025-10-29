# src/backend/retriever.py
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.chains.history_aware_retriever import create_history_aware_retriever
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from utils import summarize_chat_history  
import logging

logger = logging.getLogger(__name__)

def get_history_aware_retriever_input(
    question: str,
    chat_history_list: list,
    llm,
    base_retriever
):
    """
    Returns a retriever that uses summarized + recent history.
    """
    if not chat_history_list:
        # No history → just retrieve
        return base_retriever

    # Step 1: Summarize old history
    summary = summarize_chat_history(chat_history_list, llm)

    # Step 2: Build messages
    messages = []

    # Add summary as system context (if exists)
    if summary:
        messages.append(SystemMessage(content=f"Earlier conversation summary: {summary}"))

    # Add recent turns (last 4 messages max to control tokens)
    recent_turns = chat_history_list[-2:]  # Last 2 user-AI pairs = 4 messages
    for turn in recent_turns:
        if len(turn) > 0 and turn[0]:
            messages.append(HumanMessage(content=str(turn[0])))
        if len(turn) > 1 and turn[1]:
            messages.append(AIMessage(content=str(turn[1])))

    # Step 3: Create dynamic prompt
    contextualize_q_prompt = ChatPromptTemplate.from_messages([
        ("system", (
            "Given the conversation history (including an optional summary of earlier discussion), "
            "rephrase the latest user question as a standalone question that can be understood without history. "
            "Do NOT answer the question — only reformulate it if needed."
        )),
        MessagesPlaceholder("chat_history"),
        ("human", "{input}"),
    ])

    # Step 4: Create retriever with dynamic history
    history_aware_retriever = create_history_aware_retriever(
        llm, base_retriever, contextualize_q_prompt
    )

    return history_aware_retriever, messages

# Helper: Just return base retriever if no history
def get_base_retriever(persist_dir: str = "chroma_db"):
    from embeddings import get_embeddings
    from langchain_community.vectorstores import Chroma
    embeddings = get_embeddings()
    vectorstore = Chroma(persist_directory=persist_dir, embedding_function=embeddings)
    return vectorstore.as_retriever(search_kwargs={"k": 4})