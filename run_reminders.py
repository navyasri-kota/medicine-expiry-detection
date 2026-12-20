from apscheduler.schedulers.blocking import BlockingScheduler
from reminder import check_expiry_reminders
from db import init_db

if __name__ == "__main__":
    init_db()
    scheduler = BlockingScheduler(timezone="Asia/Kolkata")
    scheduler.add_job(
        check_expiry_reminders, "cron", hour=9, minute=0,
        id="daily_expiry_reminders", max_instances=1, coalesce=True
    )
    print("Expiry reminder worker is running. Daily check: 9:00 AM IST.")
    print("Keep this terminal open. Press Ctrl+C to stop.")
    scheduler.start()
