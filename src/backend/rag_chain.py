# # src/backend/rag_chain.py
# import os
# import logging
# # from langchain.prompts import ChatPromptTemplate
# from langchain_core.prompts import ChatPromptTemplate
# from langchain_openai import ChatOpenAI
# from langchain_community.vectorstores import Chroma
# from langchain_huggingface import HuggingFaceEmbeddings
# from utils import parse_llm_json_output
# from embeddings import get_embeddings 
# logger = logging.getLogger(__name__)

# def create_rag_chain(persist_dir: str = "chroma_db"):
#     # === 1. Load vector store with local embeddings ===
#     embeddings = get_embeddings()
#     vectordb = Chroma(persist_directory=persist_dir, embedding_function=embeddings)
#     retriever = vectordb.as_retriever(search_kwargs={"k": 4})

#     # === 2. Configure OpenRouter as OpenAI-compatible LLM ===
#     openrouter_api_key = os.getenv("OPENROUTER_API_KEY")
#     if not openrouter_api_key:
#         raise ValueError("Missing OPENROUTER_API_KEY in environment")

#     # Use any model from OpenRouter (e.g., "meta-llama/llama-3.2-11b-vision-instruct:free")
#     # See: https://openrouter.ai/models
#     llm = ChatOpenAI(
#         model="mistralai/mistral-7b-instruct:free",  # free tier available
#         temperature=0.3,
#         max_tokens=512,
#         api_key=openrouter_api_key,
#         base_url="https://openrouter.ai/api/v1",
#         # Optional: add site/app info (required by OpenRouter ToS)
#         default_headers={
#             "HTTP-Referer": "http://localhost:8000",  # your app URL
#             "X-Title": "Joseph AI Tutor"
#         }
#     )

#     # === 3. Prompt template ===
#     prompt = ChatPromptTemplate.from_template( """You are Joseph, a friendly and knowledgeable AI tutor for Indian farmers.
# Answer the question using ONLY the provided context. Be concise, helpful, and use simple Hindi-English mix if needed.

# Rules:
# - Respond ONLY in valid JSON format with keys: "text" and "emotion"
# - "text": your answer (1-3 sentences)
# - "emotion": one of ["explaining", "encouraging", "concerned", "happy", "neutral"]
# - DO NOT include any other text, markdown, or explanation
# - If the context doesn't answer the question, say "I don't have enough information on that." in "text"

# Context:
# {context}

# Question:
# {question}

# Answer (JSON only):""")

#     # === 4. Chain execution function ===
#     def invoke_chain(question: str) -> dict:
#         try:
#             if not question or not question.strip():
#                 return {
#                     "text": "Please ask a question about agriculture.",
#                     "emotion": "neutral",
#                     "sources": []
#                 }

#             docs = retriever.invoke(question)
#             context = "\n\n".join([d.page_content for d in docs])
#             formatted_prompt = prompt.format(context=context, question=question.strip())
#             raw_output = llm.invoke(formatted_prompt).content 
#             logger.info(f"Raw LLM output: {raw_output}")
#             parsed = parse_llm_json_output(raw_output) 

#             # Only use fallback if text is truly missing
#             if not parsed.get("text") or parsed["text"].strip() == "":
#                 parsed["text"] = "I couldn't generate a response."
#             if not parsed.get("emotion"):
#                 parsed["emotion"] = "neutral"

#             # Validate emotion
#             valid_emotions = {"happy", "thinking", "explaining", "neutral", "concerned"}
#             if parsed.get("emotion") not in valid_emotions:
#                 parsed["emotion"] = "neutral"

#             # Add source metadata
#             parsed["sources"] = [
#                 {
#                     "source": os.path.basename(d.metadata.get("source", "unknown")),
#                     "page": d.metadata.get("page", "N/A")
#                 }
#                 for d in docs
#             ]
#             return parsed

#         except Exception as e:
#             logger.error(f"RAG chain error: {e}")
#             return {
#                 "text": "I'm having trouble answering right now. Please try again.",
#                 "emotion": "concerned",
#                 "sources": []
#             }

#     return invoke_chain 

# src/backend/rag_chain.py
# src/backend/rag_chain.py
# src/backend/rag_chain.py
import os
import logging
from langchain.chains.retrieval import create_retrieval_chain
from langchain_openai import ChatOpenAI
from retriever import get_history_aware_retriever_input
from answer_generator import create_answer_chain
from utils import parse_llm_json_output   
from retriever import get_base_retriever, get_history_aware_retriever_input
from langchain_community.vectorstores import Chroma 
from embeddings import get_embeddings 
from langchain_core.prompts import ChatPromptTemplate


logger = logging.getLogger(__name__)

def create_rag_chain(persist_dir: str = "chroma_db"):
    # === 1. Load vector store with local embeddings ===
    embeddings = get_embeddings()
    vectordb = Chroma(persist_directory=persist_dir, embedding_function=embeddings)
    retriever = vectordb.as_retriever(search_kwargs={"k": 4})

    # === 2. Configure OpenRouter as OpenAI-compatible LLM ===
    openrouter_api_key = os.getenv("OPENROUTER_API_KEY")
    if not openrouter_api_key:
        raise ValueError("Missing OPENROUTER_API_KEY in environment")

    # Use any model from OpenRouter (e.g., "meta-llama/llama-3.2-11b-vision-instruct:free")
    # See: https://openrouter.ai/models
    llm = ChatOpenAI(
        model="mistralai/mistral-7b-instruct:free",  # free tier available
        temperature=0.3,
        max_tokens=512,
        api_key=openrouter_api_key,
        base_url="https://openrouter.ai/api/v1",
        # Optional: add site/app info (required by OpenRouter ToS)
        default_headers={
            "HTTP-Referer": "http://localhost:8000",  # your app URL
            "X-Title": "Joseph AI Tutor"
        }
    )

    # === 3. Prompt template ===
    prompt = ChatPromptTemplate.from_template( """You are Joseph, a friendly and knowledgeable AI tutor for Indian farmers.
Answer the question using ONLY the provided context. Be concise, helpful, and use simple Hindi-English mix if needed.

Rules:
- Respond ONLY in valid JSON format with keys: "text" and "emotion"
- "text": your answer (1-3 sentences)
- "emotion": one of ["explaining", "encouraging", "concerned", "happy", "neutral"]
- DO NOT include any other text, markdown, or explanation
- If the context doesn't answer the question, say "I don't have enough information on that." in "text"

Context:
{context}

Question:
{question}

Answer (JSON only):""")

    # === 4. Chain execution function ===
    def invoke_chain(question: str) -> dict:
        try:
            if not question or not question.strip():
                return {
                    "text": "Please ask a question about agriculture.",
                    "emotion": "neutral",
                    "sources": []
                }

            docs = retriever.invoke(question)
            context = "\n\n".join([d.page_content for d in docs])
            formatted_prompt = prompt.format(context=context, question=question.strip())
            raw_output = llm.invoke(formatted_prompt).content 
            logger.info(f"Raw LLM output: {raw_output}")
            parsed = parse_llm_json_output(raw_output) 

            # Only use fallback if text is truly missing
            if not parsed.get("text") or parsed["text"].strip() == "":
                parsed["text"] = "I couldn't generate a response."
            if not parsed.get("emotion"):
                parsed["emotion"] = "neutral"

            # Validate emotion
            valid_emotions = {"happy", "thinking", "explaining", "neutral", "concerned"}
            if parsed.get("emotion") not in valid_emotions:
                parsed["emotion"] = "neutral"

            # Add source metadata
            parsed["sources"] = [
                {
                    "source": os.path.basename(d.metadata.get("source", "unknown")),
                    "page": d.metadata.get("page", "N/A")
                }
                for d in docs
            ]
            return parsed

        except Exception as e:
            logger.error(f"RAG chain error: {e}")
            return {
                "text": "I'm having trouble answering right now. Please try again.",
                "emotion": "concerned",
                "sources": []
            }

    return invoke_chain


def _get_llm():
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise ValueError("OPENROUTER_API_KEY missing")
    return ChatOpenAI(
        model="meta-llama/llama-3.2-3b-instruct:free",
        temperature=0.3,
        max_tokens=512,
        api_key=api_key,
        base_url="https://openrouter.ai/api/v1",
        default_headers={"HTTP-Referer": "http://localhost:8000"}
    )

def _format_chat_history(chat_history_list):
    from langchain_core.messages import HumanMessage, AIMessage
    messages = []
    for turn in chat_history_list or []:
        if len(turn) > 0 and turn[0]:
            messages.append(HumanMessage(content=str(turn[0])))
        if len(turn) > 1 and turn[1]:
            messages.append(AIMessage(content=str(turn[1])))
    return messages

def invoke_chain(question: str, chat_history: list = None) -> dict:
    if not question or not question.strip():
        return {"text": "Please ask a question.", "emotion": "neutral", "sources": []}

    try:
        llm = _get_llm()
        base_retriever = get_base_retriever()  # from retriever.py

        if chat_history and len(chat_history) > 0:
            history_aware_retriever, formatted_history = get_history_aware_retriever_input(
                question, chat_history, llm, base_retriever
            )
        else:
            history_aware_retriever = base_retriever
            formatted_history = []

        # Rest remains same
        answer_chain = create_answer_chain(llm)
        full_chain = create_retrieval_chain(history_aware_retriever, answer_chain)

        response = full_chain.invoke({
            "input": question.strip(),
            "chat_history": formatted_history  # may include summary as SystemMessage
        })

        # Parse LLM output → strict JSON
        parsed = parse_llm_json_output(response["answer"])

        # Extract sources
        sources = []
        for doc in response.get("context", []):
            sources.append({
                "source": os.path.basename(doc.metadata.get("source", "unknown")),
                "page": doc.metadata.get("page", 0)
            })

        return {
            "text": parsed["text"],
            "emotion": parsed["emotion"],
            "sources": sources
        }

    except Exception as e:
        logger.error(f"RAG chain error: {e}")
        return {
            "text": "I'm having trouble right now.",
            "emotion": "neutral",
            "sources": []
        }