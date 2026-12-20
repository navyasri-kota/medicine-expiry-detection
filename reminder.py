from datetime import date
from db import init_db, get_db
from app import parse_expiry_date
from translations import reminder_message
from notifications import send_sms, make_voice_call

REMINDER_DAYS = [30, 15, 7, 3, 1, 0]

def already_logged(db, medicine_id, expiry, days, channel, recipient):
    return db.execute("""
        SELECT 1 FROM reminder_history
        WHERE medicine_id=? AND reminder_date=? AND days_before=?
          AND channel=? AND recipient=? AND status='sent'
    """, (medicine_id, expiry, days, channel, recipient)).fetchone() is not None

def log_result(db, medicine_id, expiry, days, channel, recipient, status, message_id="", error=""):
    db.execute("""
        INSERT INTO reminder_history
        (medicine_id,reminder_date,days_before,channel,recipient,status,provider_message_id,error)
        VALUES (?,?,?,?,?,?,?,?)
        ON CONFLICT(medicine_id,reminder_date,days_before,channel,recipient)
        DO UPDATE SET status=excluded.status, provider_message_id=excluded.provider_message_id,
                      error=excluded.error, created_at=CURRENT_TIMESTAMP
    """, (medicine_id, expiry, days, channel, recipient, status, message_id, error))

def check_expiry_reminders():
    today = date.today()
    init_db()
    with get_db() as db:
        settings = db.execute("SELECT * FROM user_settings WHERE id=1").fetchone()
        medicines = db.execute("SELECT * FROM medicines").fetchall()
        if not settings:
            return
        for med in medicines:
            expiry = parse_expiry_date(med["expiry_date"])
            if not expiry:
                continue
            days = (expiry - today).days
            if days not in REMINDER_DAYS:
                continue
            msg = reminder_message(med["name"], days, settings["language"])
            recipients = []
            if settings["phone"]:
                recipients.append(settings["phone"])
            if settings["family_enabled"] and settings["family_phone"]:
                recipients.append(settings["family_phone"])
            recipients = list(dict.fromkeys(recipients))
            for recipient in recipients:
                channels = []
                if settings["sms_enabled"]:
                    channels.append(("sms", send_sms))
                if settings["call_enabled"]:
                    channels.append(("call", make_voice_call))
                for channel, sender in channels:
                    if already_logged(db, med["id"], expiry.isoformat(), days, channel, recipient):
                        continue
                    try:
                        if channel == "call":
                            message_id = sender(recipient, msg, settings["language"])
                        else:
                            message_id = sender(recipient, msg)
                        log_result(db, med["id"], expiry.isoformat(), days, channel,
                                   recipient, "sent", message_id, "")
                    except Exception as exc:
                        log_result(db, med["id"], expiry.isoformat(), days, channel,
                                   recipient, "failed", "", str(exc))
