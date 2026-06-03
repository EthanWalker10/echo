import os
import asyncio
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
from pydub import AudioSegment
from dotenv import load_dotenv

from ..services.interview_service import InterviewService
from ..audio.tts import synthesize_audio
from ..core.logger import logger
from ..core.paths import TEMP_AUDIO_PATH

load_dotenv()

class TelegramBot:
    def __init__(self):
        """
        Initialize the Telegram Bot.
        REMINDER: Ensure the following variables are set in your .env file:
        - TELEGRAM_BOT_TOKEN
        - ALLOWED_USER_ID
        - GEMINI_API_KEY
        """
        self.token = os.getenv("TELEGRAM_BOT_TOKEN")
        if not self.token:
            raise ValueError("TELEGRAM_BOT_TOKEN not found in environment variables. Please add it to your .env file.")
        
        # Security: Read allowed user ID from environment
        allowed_id = os.getenv("ALLOWED_USER_ID")
        if not allowed_id:
            raise ValueError("ALLOWED_USER_ID not found in environment variables. Please add it to your .env file.")
        
        try:
            self.ALLOWED_USER_ID = int(allowed_id)
        except ValueError:
            raise ValueError("ALLOWED_USER_ID must be a valid integer.")

        # Check for GEMINI_API_KEY as requested for reminder
        if not os.getenv("GEMINI_API_KEY"):
            logger.warning("GEMINI_API_KEY not found in .env. The bot will start but LLM features will fail.")
        
        self.service = InterviewService()
        
        # Proxy configuration for local network
        proxy_url = "http://127.0.0.1:7897"
        self.app = (
            ApplicationBuilder()
            .token(self.token)
            .proxy_url(proxy_url)
            .get_updates_proxy_url(proxy_url)
            .build()
        )
        self._setup_handlers()

    def _setup_handlers(self):
        self.app.add_handler(CommandHandler("start", self.start_command))
        self.app.add_handler(MessageHandler(filters.VOICE, self.handle_voice))

    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        # Authorization check
        if update.message.from_user.id != self.ALLOWED_USER_ID:
            await update.message.reply_text("Sorry, this is a private AI interviewer bot.")
            return

        await update.message.reply_text(
            "Welcome to Project Echo - AI Interview Assistant!\n\n"
            "Send me a voice message to start our technical interview practice."
        )

    async def handle_voice(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        # Authorization check
        if update.message.from_user.id != self.ALLOWED_USER_ID:
            await update.message.reply_text("Sorry, this is a private AI interviewer bot.")
            return

        voice = update.message.voice
        file = await context.bot.get_file(voice.file_id)
        
        # Temporary file paths
        ogg_path = "temp_voice.ogg"
        wav_path = TEMP_AUDIO_PATH
        
        try:
            # 1. Download voice message
            logger.info(f"Downloading voice message {voice.file_id}...")
            await file.download_to_drive(ogg_path)
            
            # 2. Convert OGG to WAV using pydub
            logger.info("Converting OGG to WAV...")
            audio = AudioSegment.from_file(ogg_path, format="ogg")
            audio.export(wav_path, format="wav")
            
            # 3. Initialize service (vector cache) if needed
            await self.service._init_vector_cache()
            
            # 4. Process audio through pipeline
            logger.info("Processing audio through interview pipeline...")
            response_data = await self.service.process_audio(wav_path)
            
            # 5. Format and send text response
            markdown_text = self._format_response(response_data)
            await update.message.reply_text(markdown_text, parse_mode='MarkdownV2')
            
            # 6. Synthesize and send audio response
            next_question = response_data.get("next_question", "")
            if next_question:
                logger.info("Synthesizing next question...")
                audio_response_path = await synthesize_audio(next_question)
                if audio_response_path:
                    with open(audio_response_path, 'rb') as audio_file:
                        await update.message.reply_voice(voice=audio_file)
                    
                    if os.path.exists(audio_response_path):
                        os.remove(audio_response_path)
            
        except Exception as e:
            logger.error(f"Error handling voice message: {e}")
            await update.message.reply_text(f"Sorry, an error occurred: {self._escape_markdown(str(e))}", parse_mode='MarkdownV2')
        finally:
            # Cleanup
            if os.path.exists(ogg_path):
                os.remove(ogg_path)
            if os.path.exists(wav_path):
                os.remove(wav_path)

    def _format_response(self, data: dict) -> str:
        """
        Format the JSON response_data into MarkdownV2.
        """
        corrected = self._escape_markdown(data.get("corrected_sentence", "N/A"))
        fluency = self._escape_markdown(str(data.get("fluency_score", "N/A")))
        tech_score = self._escape_markdown(str(data.get("tech_correctness_score", "N/A")))
        tech_feedback = self._escape_markdown(data.get("tech_feedback", "N/A"))
        next_q = self._escape_markdown(data.get("next_question", "N/A"))
        
        mistakes = data.get("grammar_mistakes", [])
        mistakes_text = ""
        if mistakes:
            mistakes_text = "\n*Grammar Mistakes:*\n" + "\n".join([f"• {self._escape_markdown(m)}" for m in mistakes])
        else:
            mistakes_text = "\n*No grammar mistakes detected\\!*"

        text = (
            f"*Corrected Sentence:*\n{corrected}\n"
            f"{mistakes_text}\n\n"
            f"*Fluency Score:* {fluency}/10\n"
            f"*Tech Correctness:* {tech_score}/10\n\n"
            f"*Tech Feedback:*\n{tech_feedback}\n\n"
            f"*Next Question:*\n{next_q}"
        )
        return text

    def _escape_markdown(self, text: str) -> str:
        """
        Escape special characters for Telegram MarkdownV2.
        """
        # Characters that need escaping in MarkdownV2
        escape_chars = r'_*[]()~`>#+-=|{}.!'
        return "".join(['\\' + char if char in escape_chars else char for char in text])

    def run(self):
        logger.info("Starting Telegram Bot polling...")
        self.app.run_polling()
