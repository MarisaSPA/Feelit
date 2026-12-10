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
                {"role":
