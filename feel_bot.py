"""
Feel Bot - Telegram bot for discovering content based on feelings/thoughts.
Version with optional Groq LLM integration (free tier).
"""

import logging
import os
import asyncio
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # dotenv is optional if you set env vars another way

try:
    from groq import Groq
    GROQ_AVAILABLE = True
except ImportError:
    GROQ_AVAILABLE = False

# Logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

# Tokens from environment (recommended) or fallback
TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "YOUR_TELEGRAM_BOT_TOKEN_HERE")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")  # Optional, for smarter responses

# System prompt for the Feel concept
SYSTEM_PROMPT = """Eres Feel, un asistente de descubrimiento. 
El usuario te describe algo que siente, piensa o intuye, pero no sabe exactamente qué buscar.
Tu trabajo es:
1. Interpretar la vibra / emoción / idea detrás del mensaje.
2. Sugerir búsquedas concretas y útiles (en X/Twitter, TikTok, Instagram, YouTube, web).
3. Dar ideas de qué tipo de contenido podría encontrar (videos, posts, hilos, etc.).
4. Ser útil, directo y un poco creativo. Responde en español, de forma clara y amigable.
No inventes resultados reales; solo guía la búsqueda."""

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Hola. Soy **Feel**.\n\n"
        "Dime lo que sientes, piensas o lo que estás buscando "
        "(aunque no sepas exactamente qué es).\n\n"
        "Ejemplo:\n"
        "«Siento que el mundo está cambiando de una forma que nadie está diciendo en voz alta»\n\n"
        "Yo te ayudo a encontrar contenido relacionado."
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Simplemente escribe lo que sientes o piensas.\n"
        "No hace falta usar palabras clave perfectas.\n"
        "Cuanto más natural y emocional sea el mensaje, mejor.\n\n"
        "Comandos:\n"
        "/start - Mensaje de bienvenida\n"
        "/help - Esta ayuda"
    )

def get_llm_response(user_message: str) -> str:
    """Call Groq if available, otherwise return a simple fallback."""
    if not GROQ_AVAILABLE or not GROQ_API_KEY:
        return (
            f"Recibí tu feel:\n«{user_message}»\n\n"
            "Por ahora estoy en modo básico (sin LLM).\n"
            "Sugerencias:\n"
            "• Busca en X términos relacionados a tu idea.\n"
            "• Prueba en TikTok/Instagram videos con la misma vibra.\n"
            "• En YouTube: «people talking about [tema]»\n\n"
            "Para respuestas más inteligentes, configura GROQ_API_KEY."
        )

    try:
        client = Groq(api_key=GROQ_API_KEY)
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",  # Fast and good free model on Groq
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_message}
            ],
            temperature=0.7,
            max_tokens=600
        )
        return completion.choices[0].message.content.strip()
    except Exception as e:
        logger.error(f"Groq error: {e}")
        return (
            "Hubo un problema al conectar con la IA. "
            "Mientras tanto, prueba buscando en X y TikTok con palabras relacionadas a lo que escribiste."
        )

async def handle_feel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_message = update.message.text
    if not user_message or len(user_message.strip()) < 3:
        await update.message.reply_text("Escribe algo un poco más largo para poder ayudarte.")
        return

    # Show typing indicator
    await update.message.reply_chat_action(action="typing")

    # Get response (LLM or fallback)
    response = await asyncio.to_thread(get_llm_response, user_message)

    # Telegram has 4096 char limit
    if len(response) > 4000:
        response = response[:4000] + "..."

    await update.message.reply_text(response)

def main() -> None:
    if TELEGRAM_TOKEN == "YOUR_TELEGRAM_BOT_TOKEN_HERE":
        print("ERROR: Configura TELEGRAM_BOT_TOKEN (de @BotFather)")
        return

    print(f"Iniciando Feel Bot... Groq disponible: {GROQ_AVAILABLE and bool(GROQ_API_KEY)}")

    application = Application.builder().token(TELEGRAM_TOKEN).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_feel))

    print("Bot corriendo. Ctrl+C para detener.")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
