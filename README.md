# VYRA AI 🚀
### AI-Powered Video Intelligence & Meeting Assistant

VYRA AI is an intelligent video and audio analysis application that transforms long-form content into structured, actionable insights using AI.

Upload or provide a video/audio source, generate transcripts and summaries, extract important information, and interact with your content through an AI-powered chat interface.

## ✨ Features

- 🎙️ **Audio Transcription** – Convert audio and video content into text using OpenAI Whisper.
- 📝 **AI Summarization** – Generate concise and meaningful summaries.
- 🎯 **Action Item Extraction** – Identify tasks and actionable items.
- 💡 **Key Decision Detection** – Extract important decisions from conversations.
- ❓ **Open Questions** – Identify unanswered questions.
- 🤖 **AI Chat Assistant** – Ask questions about your uploaded content.
- 🔍 **RAG-Based Search** – Retrieve contextually relevant information from transcripts.
- 🎬 **Video/Audio Processing** – Process supported media sources, including YouTube URLs.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Interactive web interface |
| LangChain | LLM application orchestration |
| Mistral AI | AI-powered text generation |
| OpenAI Whisper | Audio transcription |
| ChromaDB | Vector storage |
| RAG | Context-aware question answering |
| yt-dlp | YouTube audio extraction |
| Python-dotenv | Environment variable management |

## 📁 Project Structure

```text
VYRA-AI/
│
├── app/
│   ├── core/
│   │   ├── transcribe.py
│   │   ├── summarize.py
│   │   ├── extractor.py
│   │   └── rag_engine.py
│   │
│   └── utils/
│       └── audio_processor.py
│
├── fronted.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## ⚙️ Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/VYRA-AI.git
cd VYRA-AI
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it:

**Windows PowerShell**
```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root:

```env
MISTRAL_API_KEY=your_mistral_api_key
```

Get your API key from the Mistral AI platform.

**Never upload your actual `.env` file or API keys to GitHub.**

### 5. Run the Application

```bash
python -m streamlit run fronted.py
```

Open the local URL displayed in your terminal.

## 🔐 Security

- API keys are stored in environment variables.
- Sensitive configuration files are excluded using `.gitignore`.
- `.env.example` provides a template without exposing credentials.

## 🚀 Future Improvements

- Multi-language transcription support.
- Advanced document and media analysis.
- Improved conversational memory.
- Exportable summaries and reports.
- Enhanced analytics and visualization.

## 👨‍💻 Author

**Bittu Kumar**

- GitHub: https://github.com/Bittukumar1j
- LinkedIn: https://www.linkedin.com/in/bittu-kumar-27b450280/

---

⭐ If you find VYRA AI interesting, consider giving this repository a star!
