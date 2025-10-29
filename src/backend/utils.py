# # src/backend/utils.py
# import json
# import re
# import logging
# from typing import Dict, Any

# logger = logging.getLogger(__name__)

# def parse_llm_json_output(raw_output: str) -> Dict[str, Any]:
#     """
#     Safely extract JSON from LLM output that may contain:
#     - Pure JSON: {"text": "...", "emotion": "..."}
#     - Markdown-wrapped JSON: ```json {...} ```
#     - Extra commentary before/after JSON
#     - Malformed or missing fields

#     Returns a dict with at least:
#     - "text": str (non-empty if possible, else fallback message)
#     - "emotion": str (one of allowed set, or "neutral")
#     """
#     if not raw_output or not isinstance(raw_output, str):
#         logger.warning("Empty or invalid LLM output received.")
#         return {
#             "text": "I'm not sure how to answer that.",
#             "emotion": "neutral"
#         }

#     raw_output = raw_output.strip()

#     # Try 1: Direct JSON parse
#     try:
#         parsed = json.loads(raw_output)
#         if _is_valid_response(parsed):
#             return _normalize_response(parsed)
#     except (json.JSONDecodeError, TypeError):
#         pass

#     # Try 2: Extract JSON from markdown code block
#     json_match = re.search(r"```(?:json)?\s*({.*?})\s*```", raw_output, re.DOTALL | re.IGNORECASE)
#     if json_match:
#         try:
#             parsed = json.loads(json_match.group(1))
#             if _is_valid_response(parsed):
#                 return _normalize_response(parsed)
#         except (json.JSONDecodeError, TypeError):
#             pass

#     # Try 3: Find any JSON-like object in the string
#     # This regex is more aggressive but safe
#     brace_match = re.search(r"\{.*\}", raw_output, re.DOTALL)
#     if brace_match:
#         try:
#             # Clean common LLM artifacts
#             candidate = brace_match.group(0)
#             candidate = re.sub(r",\s*}", "}", candidate)  # trailing comma
#             candidate = re.sub(r",\s*\]", "]", candidate)
#             parsed = json.loads(candidate)
#             if _is_valid_response(parsed):
#                 return _normalize_response(parsed)
#         except (json.JSONDecodeError, TypeError, ValueError):
#             pass

#     # Fallback: treat entire output as "text", assign neutral emotion
#     logger.warning(f"Could not parse JSON from LLM output. Using raw text. Snippet: {raw_output[:100]}...")
#     return {
#         "text": raw_output if raw_output else "I couldn't generate a response.",
#         "emotion": "neutral"
#     }

# def _is_valid_response(data: Any) -> bool:
#     """Check if parsed data has expected structure."""
#     if not isinstance(data, dict):
#         return False
#     return "text" in data or "emotion" in data

# def _normalize_response(data: Dict[str, Any]) -> Dict[str, Any]:
#     """Ensure response has required fields and valid emotion."""
#     text = str(data.get("text", "")).strip()
#     if not text:
#         text = "I don't have enough information to answer that."

#     emotion = str(data.get("emotion", "neutral")).strip().lower()
#     valid_emotions = {"happy", "thinking", "explaining", "neutral", "concerned"}
#     if emotion not in valid_emotions:
#         emotion = "neutral"

#     return {
#         "text": text,
#         "emotion": emotion
#     } 

# src/backend/utils.py
import json
import re
import logging

logger = logging.getLogger(__name__)

def parse_llm_json_output(output: str) -> dict:
    """
    Robustly extract JSON from LLM output, even if wrapped in markdown or text.
    """
    if not output:
        return {"text": "I couldn't generate a response.", "emotion": "neutral"}

    try:
        # Try direct parse first
        return json.loads(output)
    except json.JSONDecodeError:
        pass

    # Try to extract JSON from markdown code block
    json_match = re.search(r"```(?:json)?\s*({.*?})\s*```", output, re.DOTALL)
    if json_match:
        try:
            return json.loads(json_match.group(1))
        except json.JSONDecodeError:
            pass

    # Try to find first { ... } block
    json_match = re.search(r"({.*})", output, re.DOTALL)
    if json_match:
        try:
            return json.loads(json_match.group(1))
        except json.JSONDecodeError:
            pass

    # Final fallback: treat entire output as "text"
    logger.warning(f"Could not parse JSON from LLM output. Using raw text. Snippet: {output[:100]}...")
    return {
        "text": output.strip(),
        "emotion": "neutral"
    } 

def summarize_chat_history(chat_history_list: list, llm) -> str:
    """
    Summarize early part of chat history into a short paragraph.
    Keeps last 2 turns raw; summarizes the rest.
    """
    if not chat_history_list or len(chat_history_list) <= 4:
        return ""  # No need to summarize short chats

    # Keep last 2 turns raw
    recent_turns = chat_history_list[-2:]
    old_turns = chat_history_list[:-2]

    if not old_turns:
        return ""

    # Format old history as text
    history_text = "\n".join(
        f"User: {turn[0]}\nAI: {turn[1]}" 
        for turn in old_turns if len(turn) >= 2
    )

    if not history_text.strip():
        return ""

    # Summarize prompt
    summary_prompt = (
        "Summarize the following conversation between a farmer and an AI tutor "
        "into one concise paragraph (max 2 sentences). Focus on key topics discussed.\n\n"
        f"Conversation:\n{history_text}\n\nSummary:"
    )

    try:
        response = llm.invoke(summary_prompt)
        return response.content.strip()
    except Exception as e:
        # Fallback: return empty (won't break flow)
        logging.warning(f"Summarization failed: {e}")
        return ""