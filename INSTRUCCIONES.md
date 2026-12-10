# Feel Bot - Instrucciones completas

## Qué es
Bot de Telegram que recibe lo que sientes o piensas (aunque sea vago) y te ayuda a encontrar contenido relacionado en internet y redes.

## 1. Crear el bot en Telegram
1. Abre Telegram y busca **@BotFather**
2. Envíale `/newbot`
3. Elige un nombre (ej. Feel)
4. Elige un username que termine en `bot` (ej. `feel_discovery_bot`)
5. Copia el **token** que te da BotFather

## 2. Obtener API key gratuita de Groq (recomendado para respuestas inteligentes)
1. Entra a https://console.groq.com/keys
2. Crea una cuenta (solo email, sin tarjeta)
3. Crea una API key y cópiala

## 3. Configurar el bot
1. Copia `.env.example` a `.env`
2. Edita `.env` y pega tus tokens:

```
TELEGRAM_BOT_TOKEN=tu_token_de_botfather
GROQ_API_KEY=tu_key_de_groq
```

## 4. Instalar y ejecutar
```bash
pip install -r requirements.txt
python feel_bot.py
```

## 5. Probar
- Busca tu bot en Telegram
- Escribe `/start`
- Mándale cualquier mensaje tipo:
  - "Siento que algo grande está cambiando y nadie lo dice"
  - "Busco videos de gente que encontró paz sin volverse religiosa"

## Hosting 24/7 (opcional)
Para que no dependa de tu computadora:
- **Render** (gratis con límites)
- **Railway**
- **Oracle Cloud Free Tier** (siempre gratis)
- **PythonAnywhere**

Sube el código, configura las variables de entorno y corre `python feel_bot.py`.

## Notas
- Sin `GROQ_API_KEY` el bot funciona en modo básico (sugerencias simples).
- Con Groq responde de forma más inteligente interpretando el “feel”.
- Puedes cambiar el modelo en el código si quieres.
