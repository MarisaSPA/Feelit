import logging
import os
import asyncio
import urllib.parse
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

SYSTEM_PROMPT = """Eres Feel, un asistente de descubrimiento.
El usuario describe algo que siente o busca.
Responde SOLO en este formato JSON (sin texto extra):

{
  "vibe": "breve interpretación de lo que siente",
  "searches": [
    {"platform": "YouTube", "query": "términos de búsqueda en español o inglés"},
    {"platform": "TikTok", "query": "términos o hashtags"},
    {"platform": "X", "query": "términos de búsqueda"},
    {"platform": "Instagram", "query
