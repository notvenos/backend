import os
import requests

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware


# =========================================================
# APP
# =========================================================

app = FastAPI(
    title="Telegram + Netlify Backend",
    version="1.0.0"
)


# =========================================================
# CORS
# =========================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # سنحدد دومين Netlify لاحقًا
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =========================================================
# ENVIRONMENT VARIABLES
# =========================================================

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")

WEBHOOK_SECRET = os.getenv(
    "WEBHOOK_SECRET",
    "change-this-secret"
)


# =========================================================
# TELEGRAM API
# =========================================================

TELEGRAM_API_URL = (
    f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}"
    if TELEGRAM_BOT_TOKEN
    else ""
)


# =========================================================
# HOME
# =========================================================

@app.get("/")
async def home():

    return {
        "success": True,
        "service": "Telegram Backend",
        "status": "online"
    }


# =========================================================
# HEALTH CHECK
# =========================================================

@app.get("/health")
async def health():

    return {
        "success": True,
        "backend": "online",
        "telegram_configured": bool(TELEGRAM_BOT_TOKEN)
    }


# =========================================================
# API STATUS
# =========================================================

@app.get("/api/status")
async def api_status():

    return {
        "success": True,
        "backend": "online",
        "telegram": {
            "configured": bool(TELEGRAM_BOT_TOKEN)
        }
    }


# =========================================================
# SEND TELEGRAM MESSAGE
# =========================================================

def send_telegram_message(chat_id, text):

    if not TELEGRAM_BOT_TOKEN:

        print("ERROR: TELEGRAM_BOT_TOKEN is not configured.")

        return False

    url = f"{TELEGRAM_API_URL}/sendMessage"

    data = {
        "chat_id": chat_id,
        "text": text
    }

    try:

        response = requests.post(
            url,
            json=data,
            timeout=15
        )

        print("Telegram response:")
        print(response.text)

        return response.ok

    except Exception as error:

        print("Telegram error:")
        print(error)

        return False


# =========================================================
# TELEGRAM WEBHOOK
# =========================================================

@app.post("/webhook/telegram")
async def telegram_webhook(request: Request):

    try:

        update = await request.json()

        print("=================================")
        print("Telegram Update")
        print(update)
        print("=================================")

    except Exception:

        return {
            "success": False,
            "error": "Invalid JSON"
        }


    # -----------------------------------------------------
    # Get message
    # -----------------------------------------------------

    message = update.get("message")

    if not message:

        return {
            "success": True,
            "message": "Update received"
        }


    # -----------------------------------------------------
    # Chat
    # -----------------------------------------------------

    chat = message.get("chat", {})

    chat_id = chat.get("id")


    # -----------------------------------------------------
    # User
    # -----------------------------------------------------

    user = message.get("from", {})

    username = user.get("username", "")

    first_name = user.get("first_name", "")


    # -----------------------------------------------------
    # Text
    # -----------------------------------------------------

    text = message.get("text", "")


    print(
        f"Message from @{username} "
        f"({first_name}): {text}"
    )


    # -----------------------------------------------------
    # Reply
    # -----------------------------------------------------

    if chat_id and text:

        reply = (
            f"مرحباً {first_name} 👋\n\n"
            f"وصلت رسالتك بنجاح.\n\n"
            f"رسالتك:\n{text}"
        )

        send_telegram_message(
            chat_id,
            reply
        )


    return {
        "success": True
    }


# =========================================================
# TEST TELEGRAM
# =========================================================

@app.get("/api/test-telegram")
async def test_telegram():

    if not TELEGRAM_BOT_TOKEN:

        return {
            "success": False,
            "error": "TELEGRAM_BOT_TOKEN is not configured"
        }


    try:

        url = f"{TELEGRAM_API_URL}/getMe"

        response = requests.get(
            url,
            timeout=15
        )

        return response.json()

    except Exception as error:

        return {
            "success": False,
            "error": str(error)
        }


# =========================================================
# SET TELEGRAM WEBHOOK
# =========================================================

@app.get("/api/webhook-info")
async def webhook_info():

    if not TELEGRAM_BOT_TOKEN:

        return {
            "success": False,
            "error": "TELEGRAM_BOT_TOKEN is not configured"
        }


    try:

        url = f"{TELEGRAM_API_URL}/getWebhookInfo"

        response = requests.get(
            url,
            timeout=15
        )

        return response.json()

    except Exception as error:

        return {
            "success": False,
            "error": str(error)
        }


# =========================================================
# WEBSITE API EXAMPLE
# =========================================================

@app.get("/api/message")
async def website_message():

    return {
        "success": True,
        "message": "Backend يعمل بنجاح 🚀"
    }


# =========================================================
# RUN
# =========================================================

if __name__ == "__main__":

    import uvicorn

    port = int(
        os.getenv(
            "PORT",
            "8000"
        )
    )

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=port
    )