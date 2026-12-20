
import os
import re
import uuid
from pathlib import Path
from datetime import date, datetime
from calendar import monthrange

from flask import (
    Flask, render_template, request, redirect,
    url_for, flash, jsonify, send_from_directory
)
from dotenv import load_dotenv
from werkzeug.utils import secure_filename

from db import init_db, get_db
from ocr_service import scan_image, allowed_file
from translations import LANGUAGES

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

app = Flask(__name__)

app.secret_key = os.getenv(
    "SECRET_KEY",
    "local-development-key-change-before-deployment"
)

app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024
app.config["UPLOAD_FOLDER"] = str(UPLOAD_DIR)


# ---------------- DATE VALIDATION ----------------

def parse_expiry_date(value):
    """Accept ISO, DD/MM/YYYY, DD-MM-YYYY, MM/YYYY,
    MM-YYYY, or YYYY-MM formats."""

    if not value:
        return None

    value = value.strip()

    formats = (
        "%Y-%m-%d",
        "%d/%m/%Y",
        "%d-%m-%Y",
        "%Y/%m/%d"
    )

    for fmt in formats:
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            pass

    # MM/YYYY or MM-YYYY
    match = re.fullmatch(r"(\d{1,2})[/-](\d{4})", value)

    if match:
        month = int(match.group(1))
        year = int(match.group(2))

        if 1 <= month <= 12:
            return date(year, month, monthrange(year, month)[1])

    # YYYY-MM
    match = re.fullmatch(r"(\d{4})-(\d{1,2})", value)

    if match:
        year = int(match.group(1))
        month = int(match.group(2))

        if 1 <= month <= 12:
            return date(year, month, monthrange(year, month)[1])

    return None


# ---------------- MEDICINE STATUS ----------------

def medicine_status(expiry_text):

    expiry = parse_expiry_date(expiry_text)

    if not expiry:
        return "Unknown", None

    days = (expiry - date.today()).days

    if days < 0:
        return "Expired", days

    if days <= 30:
        return "Expiring Soon", days

    return "Safe", days


# ---------------- DASHBOARD ----------------

@app.route("/")
def index():

    with get_db() as db:

        rows = db.execute(
            "SELECT * FROM medicines ORDER BY expiry_date ASC"
        ).fetchall()

        settings_row = db.execute(
            "SELECT * FROM user_settings WHERE id=1"
        ).fetchone()

        history = db.execute("""
            SELECT rh.*, m.name AS medicine_name
            FROM reminder_history rh
            LEFT JOIN medicines m ON m.id=rh.medicine_id
            ORDER BY rh.created_at DESC
            LIMIT 8
        """).fetchall()

    medicines = []

    for row in rows:

        item = dict(row)

        item["status"], item["days_left"] = medicine_status(
            item["expiry_date"]
        )

        medicines.append(item)

    upcoming = [
        m for m in medicines
        if m["days_left"] is not None
        and 0 <= m["days_left"] <= 30
    ]

    today_count = sum(
        1 for m in medicines if m["days_left"] == 0
    )

    return render_template(
        "index.html",
        medicines=medicines,
        total=len(medicines),
        expired=sum(
            m["status"] == "Expired" for m in medicines
        ),
        expiring=len(upcoming),
        safe=sum(
            m["status"] == "Safe" for m in medicines
        ),
        due_today=today_count,
        upcoming=upcoming[:6],
        history=history,
        settings=dict(settings_row) if settings_row else {},
        languages=LANGUAGES
    )


# ---------------- SAVE MEDICINE ----------------

@app.route("/medicine/save", methods=["POST"])
def save_medicine():

    name = request.form.get("name", "").strip()
    expiry_raw = request.form.get("expiry_date", "").strip()

    if not name or not parse_expiry_date(expiry_raw):
        flash(
            "Enter a medicine name and a valid expiry date.",
            "error"
        )
        return redirect(url_for("index"))

    manufacture = request.form.get(
        "manufacture_date", ""
    ).strip()

    if manufacture and not parse_expiry_date(manufacture):
        flash(
            "Enter a valid manufacture date or leave it blank.",
            "error"
        )
        return redirect(url_for("index"))

    try:
        quantity = max(
            1,
            int(request.form.get("quantity", "1"))
        )
    except (ValueError, TypeError):
        quantity = 1

    image_name = request.form.get("image_path", "").strip()

    if image_name:
        image_name = Path(image_name).name

        if not (UPLOAD_DIR / image_name).is_file():
            image_name = ""

    expiry = parse_expiry_date(expiry_raw).isoformat()

    manufacture = (
        parse_expiry_date(manufacture).isoformat()
        if manufacture else ""
    )

    with get_db() as db:

        db.execute("""
            INSERT INTO medicines
            (
                name,
                batch_number,
                manufacture_date,
                expiry_date,
                quantity,
                notes,
                image_path
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            name,
            request.form.get("batch_number", "").strip(),
            manufacture,
            expiry,
            quantity,
            request.form.get("notes", "").strip(),
            image_name
        ))

    flash("Medicine saved successfully.", "success")

    return redirect(url_for("index"))


# ---------------- DELETE MEDICINE ----------------

@app.route("/medicine/delete/<int:medicine_id>", methods=["POST"])
def delete_medicine(medicine_id):

    with get_db() as db:

        row = db.execute(
            "SELECT image_path FROM medicines WHERE id=?",
            (medicine_id,)
        ).fetchone()

        db.execute(
            "DELETE FROM medicines WHERE id=?",
            (medicine_id,)
        )

    if row and row["image_path"]:

        try:
            image_path = UPLOAD_DIR / Path(
                row["image_path"]
            ).name

            image_path.unlink(missing_ok=True)

        except OSError:
            pass

    flash("Medicine deleted.", "success")

    return redirect(url_for("index"))


# ---------------- OCR IMAGE SCANNING ----------------

@app.route("/scan", methods=["POST"])
def scan():

    image = request.files.get("image")

    if not image or not image.filename:
        return jsonify(
            success=False,
            message="Choose or capture a medicine image first."
        ), 400

    if not allowed_file(image.filename):
        return jsonify(
            success=False,
            message="Use PNG, JPG or JPEG image formats."
        ), 400

    filename = f"{uuid.uuid4().hex}.jpg"
    path = UPLOAD_DIR / filename

    try:

        from PIL import Image, ImageOps

        # Read uploaded or camera-captured image
        img = Image.open(image.stream)

        # Correct image orientation
        img = ImageOps.exif_transpose(img).convert("RGB")

        # Resize image for OCR processing
        img.thumbnail((1600, 1600))

        # Save image
        img.save(path, "JPEG", quality=88)

        # Extract text and dates using OCR
        ocr_result = scan_image(str(path))

        if not isinstance(ocr_result, dict):
            raise ValueError(
                "OCR service must return a dictionary."
            )

        if ocr_result.get("error"):
            raise RuntimeError(ocr_result["error"])

        extracted_text = ocr_result.get(
            "extracted_text", ""
        )

        dates = {
            "expiry_date": ocr_result.get("expiry_date"),
            "manufacturing_date": ocr_result.get(
                "manufacturing_date"
            )
        }

        return jsonify(
            success=True,
            filename=filename,
            image_path=filename,
            ocr_text=extracted_text,
            dates=dates,
            message=(
                "Scan complete. Verify the extracted "
                "medicine details before saving."
            )
        )

    except Exception as exc:

        path.unlink(missing_ok=True)

        return jsonify(
            success=False,
            message=str(exc)
        ), 400


# ---------------- DISPLAY UPLOADED IMAGES ----------------

@app.route("/uploads/<path:filename>")
def uploaded_file(filename):

    return send_from_directory(
        UPLOAD_DIR,
        secure_filename(filename)
    )


# ---------------- SETTINGS ----------------

@app.route("/settings", methods=["GET", "POST"])
def settings():

    if request.method == "POST":

        phone = request.form.get("phone", "").strip()

        family_phone = request.form.get(
            "family_phone", ""
        ).strip()

        language = request.form.get("language", "en")

        phone_re = re.compile(r"^\+[1-9]\d{7,14}$")

        if language not in LANGUAGES:
            language = "en"

        if phone and not phone_re.fullmatch(phone):
            flash(
                "Use international phone format, "
                "for example +91XXXXXXXXXX.",
                "error"
            )
            return redirect(url_for("settings"))

        if family_phone and not phone_re.fullmatch(family_phone):
            flash(
                "Check the family phone number. "
                "Use +countrycode format.",
                "error"
            )
            return redirect(url_for("settings"))

        sms = int(bool(request.form.get("sms_enabled")))
        call = int(bool(request.form.get("call_enabled")))
        family = int(bool(request.form.get("family_enabled")))

        if (sms or call) and not phone:
            flash(
                "Enter your phone number before enabling SMS or calls.",
                "error"
            )
            return redirect(url_for("settings"))

        if family and not family_phone:
            flash(
                "Enter a family phone number or disable family reminders.",
                "error"
            )
            return redirect(url_for("settings"))

        with get_db() as db:

            db.execute("""
                UPDATE user_settings
                SET phone=?,
                    family_phone=?,
                    language=?,
                    sms_enabled=?,
                    call_enabled=?,
                    family_enabled=?
                WHERE id=1
            """, (
                phone,
                family_phone,
                language,
                sms,
                call,
                family
            ))

        flash("Reminder settings saved.", "success")

        return redirect(url_for("settings"))

    with get_db() as db:

        settings_row = db.execute(
            "SELECT * FROM user_settings WHERE id=1"
        ).fetchone()

        history = db.execute("""
            SELECT *
            FROM reminder_history
            ORDER BY created_at DESC
            LIMIT 30
        """).fetchall()

    return render_template(
        "settings.html",
        settings=dict(settings_row) if settings_row else {},
        languages=LANGUAGES,
        history=history
    )


# ---------------- SAFE DISPOSAL ----------------

@app.route("/disposal")
def disposal():

    return render_template("disposal.html")


# ---------------- FILE SIZE ERROR ----------------

@app.errorhandler(413)
def too_large(error):

    return jsonify(
        success=False,
        message="Image too large. Maximum size is 8 MB."
    ), 413


# ---------------- RUN APPLICATION ----------------

if __name__ == "__main__":

    init_db()

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
