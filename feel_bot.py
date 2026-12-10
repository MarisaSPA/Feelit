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
    "You are Feel, a discovery assistant. "
    "The user describes a feeling or thought. "
    "IMPORTANT: Reply in the EXACT same language the user used. "
    "If the user writes in Russian, reply in Russian. If in English, reply in English. If in Spanish, reply in Spanish. "
    "Reply ONLY in this JSON format (no extra text):\n"
    '{"vibe": "short interpretation in the user language", "searches": [{"platform": "YouTube", "query": "search terms in user language"}, '
    '{"platform": "TikTok", "query": "terms"}, {"platform": "X", "query": "terms"}, '
    '{"platform": "Instagram", "query": "terms"}, {"platform": "Web", "query": "terms"}]}'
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
                {"role": "system", "content": SYSTEM
