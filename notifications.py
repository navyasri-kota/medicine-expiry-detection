import os
from html import escape
from dotenv import load_dotenv
load_dotenv()

def send_sms(to_number, message):
    """Requires a configured Twilio account and approved destination setup."""
    sid = os.getenv("TWILIO_ACCOUNT_SID", "")
    token = os.getenv("TWILIO_AUTH_TOKEN", "")
    from_number = os.getenv("TWILIO_PHONE", "")
    if not all([sid, token, from_number]):
        raise RuntimeError("Twilio SMS is not configured. Add credentials to .env.")
    from twilio.rest import Client
    result = Client(sid, token).messages.create(
        body=message, from_=from_number, to=to_number
    )
    return result.sid

def make_voice_call(to_number, message, language="en"):
    """Voice language/voice availability depends on Twilio's supported voices and account."""
    sid = os.getenv("TWILIO_ACCOUNT_SID", "")
    token = os.getenv("TWILIO_AUTH_TOKEN", "")
    from_number = os.getenv("TWILIO_PHONE", "")
    if not all([sid, token, from_number]):
        raise RuntimeError("Twilio voice calling is not configured. Add credentials to .env.")
    from twilio.rest import Client
    voice_languages = {
        "en": "en-IN", "hi": "hi-IN", "te": "te-IN",
        "ta": "ta-IN", "kn": "kn-IN"
    }
    lang = voice_languages.get(language, "en-IN")
    twiml = f'<Response><Say language="{lang}">{escape(message)}</Say></Response>'
    result = Client(sid, token).calls.create(
        twiml=twiml, from_=from_number, to=to_number
    )
    return result.sid
