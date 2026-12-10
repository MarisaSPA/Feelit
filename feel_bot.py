import logging
import os
import asyncio
import urllib.parse
import json
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

try:
    from groq import Groq
    GROQ_AVAILABLE = True
except ImportError:
    GROQ_AVAILABLE = False

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "YOUR_TELEGRAM_BOT_TOKEN_HERE")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

SYSTEM_PROMPT = (
    "Eres Feel, un asistente de descubrimiento. "
    "El usuario describe algo que siente o busca. "
    "Responde en el MISMO idioma que use el usuario. "
    "Responde SOLO en este formato JSON (sin texto extra):\n"
    '{"vibe": "breve interpretacion en el idioma del usuario", "searches": [{"platform": "YouTube", "query": "terminos en el idioma del usuario"}, '
    '{"platform": "TikTok", "query": "terminos"}, {"platform": "X", "query": "terminos"}, '
    '{"platform": "Instagram", "query": "terminos"}, {"platform": "Web", "query": "terminos"}]}'
)

def make_link(platform: str, query: str) -> str:
    q = urllib.parse.quote_plus(query)
    p = platform.lower()
    if p == "youtube":
        return f"https://www.youtube.com/results?search_query={q}"
    elif p == "tiktok":
        return f"https://www.tiktok.com/search?q={q}"
    elif p in ["x", "twitter"]:
        return f"https://x.com/search?q={q}&src=typed_query"
    elif p == "instagram":
        return f"https://www.instagram.com/explore/search/keyword/?q={q}"
    else:
        return f"https://www.google.com/search?q={q}"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Hola. Soy Feel.\n\n"
        "Dime lo que sientes o lo que estás buscando (en cualquier idioma).\n"
        "Te doy links directos."
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text("Escribe lo que sientes. Te doy links listos. Puedes escribir en cualquier idioma.")

def get_llm_response(user_message: str) -> str:
    if not GROQ_AVAILABLE or not GROQ_API_KEY:
        return "IA no disponible."

    try:
        client = Groq(api_key=GROQ_API_KEY)
        completion = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_message}
            ],
            temperature=0.6,
            max_tokens=600
        )
        raw = completion.choices[0].message.content.strip()
        data = json.loads(raw)
        vibe = data.get("vibe", "")
        searches = data.get("searches", [])

        lines = [f"**Vibra:** {vibe}\n"]
        for s in searches:
            platform = s.get("platform", "Web")
            query = s.get("query", "")
            if query:
                link = make_link(platform, query)
                lines.append(f"• [{platform}: {query}]({link})")
        return "\n".join(lines) if len(lines) > 1 else "No pude generar búsquedas."
    except Exception as e:
        logger.error(f"Error: {e}")
        q = urllib.parse.quote_plus(user_message)
        return (
            f"**Vibra:** {user_message}\n\n"
            f"• [YouTube](https://www.youtube.com/results?search_query={q})\n"
            f"• [TikTok](https://www.tiktok.com/search?q={q})\n"
            f"• [X](https://x.com/search?q={q})\n"
            f"• [Google](https://www.google.com/search?q={q})"
        )

async def handle_feel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_message = update.message.text
    if not user_message or len(user_message.strip()) < 3:
        await update.message.reply_text("Escribe algo un poco más largo.")
        return

    await update.message.reply_chat_action(action="typing")
    response = await asyncio.to_thread(get_llm_response, user_message)
    await update.message.reply_text(response, parse_mode="Markdown", disable_web_page_preview=True)

def main() -> None:
    if TELEGRAM_TOKEN == "YOUR_TELEGRAM_BOT_TOKEN_HERE":
        print("ERROR: Configura TELEGRAM_BOT_TOKEN")
        return

    print(f"Iniciando Feel Bot... Groq: {GROQ_AVAILABLE and bool(GROQ_API_KEY)}")
    application = Application.builder().token(TELEGRAM_TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_feel))
    print("Bot corriendo.")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
