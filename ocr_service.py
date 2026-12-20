
import easyocr
import re

# Allowed image extensions
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}

# Initialize EasyOCR reader
reader = easyocr.Reader(['en'], gpu=False)


# Check whether uploaded file is an image
def allowed_file(filename):
    return (
        '.' in filename and
        filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS
    )


# Scan medicine image using OCR
def scan_image(image_path):
    try:
        # Read text from medicine image
        results = reader.readtext(image_path)

        extracted_text = []

        for result in results:
            text = result[1]
            extracted_text.append(text)

        full_text = " ".join(extracted_text)

        # Find expiry date
        date_pattern = r'\b(0?[1-9]|1[0-2])[/.-](20\d{2})\b'
        expiry_match = re.search(
            date_pattern, full_text, re.IGNORECASE
        )

        expiry_date = (
            expiry_match.group(0) if expiry_match else None
        )

        # Find manufacturing date
        mfg_pattern = (
            r'(?:MFG|MFD|MANUFACTURED)\s*[:.-]?\s*'
            r'(\d{1,2}[/.-]\d{4})'
        )

        mfg_match = re.search(
            mfg_pattern, full_text, re.IGNORECASE
        )

        manufacturing_date = (
            mfg_match.group(1) if mfg_match else None
        )

        # Return extracted details
        return {
            'extracted_text': full_text,
            'expiry_date': expiry_date,
            'manufacturing_date': manufacturing_date
        }

    except Exception as e:
        return {
            'extracted_text': '',
            'expiry_date': None,
            'manufacturing_date': None,
            'error': str(e)
        }
