import logging
import pyotp
import httpx
import time

# === CONFIGURATION ===
BOT_TOKEN = "8470668388:AAFO6ZKsXFupta36_CExt5MMFEIdXKZboBE"
API_URL = f"https://api.telegram.org/bot{BOT_TOKEN}"

# In-memory store
user_secrets = {}

# Logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

def get_updates(offset=None):
    params = {"timeout": 25, "offset": offset}
    try:
        r = httpx.get(f"{API_URL}/getUpdates", params=params, timeout=30)
        r.raise_for_status()
        return r.json()["result"]
    except Exception as e:
        logging.warning(f"get_updates failed: {e}")
        return []

def send_message(chat_id, text):
    try:
        httpx.post(f"{API_URL}/sendMessage", json={"chat_id": chat_id, "text": text}, timeout=10)
    except Exception as e:
        logging.warning(f"send_message failed: {e}")

def main():
    print("🚀 AuthCode Bot is running...")
    offset = None
    while True:
        updates = get_updates(offset)
        for update in updates:
            offset = update["update_id"] + 1
            if "message" not in update:
                continue

            msg = update["message"]
            chat_id = msg["chat"]["id"]
            text = msg.get("text", "").strip()

            if not text:
                continue

            if text.startswith("/start"):
                send_message(
                    chat_id,
                    "👋 Hi! I'm your AuthCode Bot.\n\n"
                    "Send me your 2FA secret (Base32 format) and I'll give you the current OTP.\n"
                    "You can also store your secret and get codes later by using /code."
                )

            elif text.startswith("/code"):
                if chat_id not in user_secrets:
                    send_message(chat_id, "⚠ No secret saved. Send me your 2FA secret first.")
                else:
                    code = pyotp.TOTP(user_secrets[chat_id]).now()
                    send_message(chat_id, f"🔑 Your OTP: {code}")

            else:
                # Assume it's a secret
                secret = text.replace(" ", "")
                try:
                    pyotp.TOTP(secret)  # validate secret
                    user_secrets[chat_id] = secret
                    send_message(chat_id, "✅ Secret saved! Use /code to get your OTP anytime.")
                except Exception:
                    send_message(chat_id, "❌ Invalid 2FA secret. Please try again.")

        time.sleep(1)

if __name__ == "__main__":
    main()