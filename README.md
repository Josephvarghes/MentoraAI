# 🌾 MentorAI  
An emotion-aware, voice-first AI tutor designed for Indian farmers — built with RAG, local LLMs, and a friendly animated mascot.  

Ask English:  
> “hi” → Get a clear, grounded answer with empathy.  

---

## ✨ Features

- 🎙️ **Voice Input & Output** — Speak naturally, hear smooth responses  
- 😊 **Emotion-Aware AI** — Mascot changes expression (explaining 😌, happy 😊, concerned 🤔, neutral 👋)  
- 📘 **Grounded Answers** — All responses are backed by agricultural PDFs (no hallucinations)  
- 🔉 **Offline-Capable** — Local STT (Whisper) + TTS (pyttsx3) for no-internet zones  
- 🧠 **Free LLM** — Uses Llama 3.2 3B via OpenRouter (no OpenAI key required)  
- 📱 **Mobile-First UI** — Optimized for low-end Android phones  

---

## 🛠️ Tech Stack

### 🧩 Backend (`src/backend/`)
- **Framework:** FastAPI  
- **RAG Engine:** LangChain (Classic 0.2.x stable)  
- **Embeddings:** `all-MiniLM-L6-v2` (Hugging Face)  
- **Vector DB:** Chroma  
- **LLM:** OpenRouter → `meta-llama/llama-3.2-3b-instruct:free`  
- **STT:** Local Whisper (base model)  
- **TTS:** ElevenLabs / pyttsx3 fallback  

### 💻 Frontend (`src/frontend/`)
- **Framework:** React + Vite  
- **Styling:** Tailwind CSS v4  
- **Animations:** Lottie + CSS (emotion-aware mascot)  
- **Voice:** Web Audio API (no external dependencies)  

---

## ⚙️ Setup Guide

### 1️⃣ Clone the Repository
```bash
git clone https://github.com/Josephvarghes/MentoraAI.git
cd mentorai
