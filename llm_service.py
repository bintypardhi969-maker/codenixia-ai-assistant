import os
import requests
from dotenv import load_dotenv

load_dotenv()

SYSTEM_INSTRUCTION = """
You are a knowledgeable, helpful, and versatile AI Assistant inside a Business & Course Automation web app.
Answer ANY question the user asks—whether about courses, services, workflows, technology, coding, science, general knowledge, or everyday topics—clearly, accurately, and concisely.
When relevant, you can also help with business automation, course guidance, or suggest using the Lead Capture Form on the page for personalized callbacks or consultations, without restricting your answers to only business topics.
"""

GROQ_CANDIDATE_MODELS = [
    "llama-3.1-8b-instant",
    "llama-3.3-70b-versatile",
    "qwen/qwen3-32b",
    "meta-llama/llama-4-scout-17b-16e-instruct",
]

SKIP_MODEL_KEYWORDS = (
    "whisper",
    "guard",
    "orpheus",
    "tts",
    "audio",
    "embed",
    "moderation",
)


def _fallback_reply(user_message: str) -> str:
    clean_msg = user_message.strip()
    if not clean_msg:
        return "Hello! Ask me anything—courses, automation workflows, coding, or any general question."
    low = clean_msg.lower()
    if any(w in low for w in ["hi", "hello", "hii", "hey", "namaste"]):
        return (
            "Hello! How can I help you today? Feel free to ask me any question about "
            "courses, AI automation, technology, or any general topic."
        )
    return (
        f"You asked: \"{clean_msg}\". Live AI service is currently unreachable or not configured, "
        "so please check your API key/network connection and try again. "
        "If you also want a callback or course/service details, you can fill out the Lead Capture Form on the page."
    )


def _is_chat_model(model_id: str) -> bool:
    low = model_id.lower()
    return not any(k in low for k in SKIP_MODEL_KEYWORDS)


def _get_available_groq_models(headers: dict) -> list:
    try:
        resp = requests.get(
            "https://api.groq.com/openai/v1/models", headers=headers, timeout=15
        )
        if resp.ok:
            data = resp.json().get("data", [])
            return [
                m.get("id")
                for m in data
                if m.get("id") and _is_chat_model(m.get("id"))
            ]
    except Exception:
        pass
    return []


def generate_assistant_reply(user_message: str) -> str:
    api_key = (
        os.getenv("GROQ_API_KEY", "").strip()
        or os.getenv("GEMINI_API_KEY", "").strip()
    )
    if not api_key:
        return _fallback_reply(user_message)

    if api_key.startswith("gsk_"):
        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        }

        models_to_try = [m for m in GROQ_CANDIDATE_MODELS if _is_chat_model(m)]
        for m in _get_available_groq_models(headers):
            if m not in models_to_try:
                models_to_try.append(m)

        last_error = ""
        for model_name in models_to_try:
            payload = {
                "model": model_name,
                "messages": [
                    {"role": "system", "content": SYSTEM_INSTRUCTION.strip()},
                    {"role": "user", "content": user_message},
                ],
                "temperature": 0.5,
            }
            try:
                resp = requests.post(url, headers=headers, json=payload, timeout=25)
                if resp.ok:
                    data = resp.json()
                    content = (
                        data.get("choices", [{}])[0]
                        .get("message", {})
                        .get("content", "")
                        .strip()
                    )
                    if content:
                        return content
                if resp.status_code in (400, 404):
                    last_error = f"{resp.status_code} {resp.text}"
                    continue
                return f"Assistant error: {resp.status_code} {resp.text}"
            except Exception as exc:
                last_error = str(exc)

        return _fallback_reply(user_message) if not last_error else f"Assistant error: {last_error}"

    return _fallback_reply(user_message)