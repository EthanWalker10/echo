# Echo: AI-Native Tech Interview Assistant

Echo is a voice-driven, AI-powered technical interview assistant designed to help non-native English speakers practice for global engineering roles. It acts as a strict, intelligent sparring partner that not only evaluates your spoken English fluency but also tests the depth of your technical knowledge based on your own study notes.

## 🌟 Key Features

*   **Voice-First Interaction:** Records your spoken responses via your microphone and provides synthesized voice feedback. 
*   **Knowledge Base Integration (RAG):** Echo automatically scans your local Markdown files (such as `my_notes` and `interview_pool`). It generates semantic vector embeddings using the `gemini-embedding-2` model and caches them for real-time context retrieval[cite: 1].
*   **Adversarial Technical Evaluation:** The AI acts as a tough interviewer. If it detects architectural flaws or conceptual errors in your retrieved notes, it generates "trap questions" to test your critical thinking and ability to self-correct under pressure[cite: 1].
*   **Structured Feedback Engine:** Utilizes the `gemini-3.5-flash` model's multimodal capabilities to analyze your audio and return strict JSON feedback[cite: 1]. You get a detailed breakdown of your grammar mistakes, a fluency score, a technical correctness score, and corrected vocabulary[cite: 1].
*   **Long-Term Memory & Growth Tracking:** Echo maintains a sliding window of your recent conversational rounds and compresses historical data into a memory profile[cite: 1]. It actively tracks your "weak grammar" and "weak tech concepts," moving them to "mastered" only when you prove your understanding in subsequent answers[cite: 1].
*   **Rich Terminal UI:** Displays elegant, color-coded feedback panels directly in your terminal[cite: 1].

## 🛠️ Tech Stack

*   **Core:** Python, `asyncio`, `pydantic`[cite: 1]
*   **AI & LLM:** `google-genai` (Gemini API for embeddings, multimodal audio processing, and structured JSON outputs)[cite: 1]
*   **Audio Processing:** `sounddevice`, `numpy`, `scipy` for recording[cite: 1]; `edge-tts` and `pygame` for speech synthesis and playback[cite: 1]
*   **UI:** `rich` library for terminal rendering[cite: 1]

## 🚀 Getting Started

### Prerequisites
1.  Python 3.8+
2.  A valid Gemini API Key.

### Installation

1.  Clone the repository:
```bash
    git clone [https://github.com/yourusername/echo.git](https://github.com/yourusername/echo.git)
    cd echo
    ```
2.  Install dependencies (Assuming a `requirements.txt` is present):
```bash
    pip install -r requirements.txt
    ```
3.  Set up your environment variables:
    Create a `.env` file in the root directory and add your API key:
```env
    GEMINI_API_KEY=your_api_key_here
    ```

### Directory Structure

Upon running, Echo will automatically initialize the necessary directories for your knowledge base and memory tracking[cite: 1]:
*   `data/knowledge_base/my_notes/`: Drop your technical Markdown notes here[cite: 1].
*   `data/knowledge_base/interview_pool/`: Drop specific interview question sets here[cite: 1].
*   `memory/`: Stores your current session, compressed metrics, and historical performance JSON files[cite: 1].

### Usage

Run the main loop:
```bash
python main.py