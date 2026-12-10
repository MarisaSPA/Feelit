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

logging.basicConfig(format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO)
logger = logging.getLogger(__name__)

TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

def make_link(platform, query):
    q = urllib.parse.quote_plus(query)
    p = platform.lower()
    if p == "youtube":
        return f"https://www.youtube.com/results?search_query={q}"
    if p == "tiktok":
        return f"https://www.tiktok.com/search?q={q}"
    if p in ["x", "twitter"]:
        return f"https://x.com/search?q={q}"
    if p == "instagram":
        return f"https://www.instagram.com/explore/search/keyword/?q={q}"
    if p == "facebook":
        return f"https://www.facebook.com/search/top/?q={q}"
    return f"https://www.google.com/search?q={q}"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Hola. Soy Feel. Dime lo que sientes (cualquier idioma).")

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Escribe lo que sientes. Te doy links en YouTube, TikTok, Instagram, Facebook, X y Web.")

def get_llm_response(user_message: str) -> str:
    if not GROQ_AVAILABLE or not GROQ_API_KEY:
        return "IA no disponible."
    try:
        client = Groq(api_key=GROQ_API_KEY)
        prompt = (
            "Reply in the EXACT same language as the user message. "
            "Return ONLY valid JSON with this structure: "
            "{\"vibe\": \"short interpretation in user language\", "
            "\"searches\": ["
            "{\"platform\": \"YouTube\", \"query\": \"search terms in user language\"}, "
            "{\"platform\": \"TikTok\", \"query\": \"search terms in user language\"}, "
            "{\"platform\": \"Instagram\", \"query\": \"search terms in user language\"}, "
            "{\"platform\": \"Facebook\", \"query\": \"search terms in user language\"}, "
            "{\"platform\": \"X\", \"query\": \"search terms in user language\"}, "
            "{\"platform\": \"Web\", \"query\": \"search terms in user language\"}"
            "]}"
        )
        completion = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {"role": "system", "content": prompt},
                {"role": "user", "content": user_message}
            ],
            temperature=0.5,
            max_tokens=700
        )
        raw = completion.choices[0].message.content.strip()
        data = json.loads(raw)
        vibe = data.get("vibe", "")
        lines = [f"**Vibra:** {vibe}\n"]
        for s in data.get("searches", []):
            platform = s.get("platform", "Web")
            query = s.get("query", "")
            if query:
                lines.append(f"• [{platform}: {query}]({make_link(platform, query)})")
        return "\n".join(lines) if len(lines) > 1 else "No pude generar búsquedas."
    except Exception as e:
        logger.error(str(e))
        q = urllib.parse.quote_plus(user_message)
        return (
            f"• [YouTube](https://www.youtube.com/results?search_query={q})\n"
            f"• [TikTok](https://www.tiktok.com/search?q={q})\n"
            f"• [Instagram](https://www.instagram.com/explore/search/keyword/?q={q})\n"
            f"• [Facebook](https://www.facebook.com/search/top/?q={q})\n"
            f"• [X](https://x.com/search?q={q})\n"
            f"• [Web](https://www.google.com/search?q={q})"
        )

async def handle_feel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text or ""
    if len(text.strip()) < 3:
        await update.message.reply_text("Escribe algo más largo.")
        return
    await update.message.reply_chat_action("typing")
    response = await asyncio.to_thread(get_llm_response, text)
    await update.message.reply_text(response, parse_mode="Markdown", disable_web_page_preview=True)

def main():
    app = Application.builder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_feel))
    print("Bot corriendo")
    app.run_polling()

if __name__ == "__main__":
    main()
