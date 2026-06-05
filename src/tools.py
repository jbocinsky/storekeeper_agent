import os
import re

from dotenv import load_dotenv

load_dotenv()

PASSCODE = os.getenv("STORE_ASSISTANT_PASSCODE")


class Tools:
    def __init__(self, db):
        self.db = db

    def validate_phone(self, phone: str) -> bool:
        # Pattern: ^\(\+\d{1,2}\s)?\(?\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}$
        # Intuition:
        # - (\+\d{1,2}\s)? : optional country code (+ followed by 1-2 digits and space)
        # - \(?\d{3}\)? : area code (3 digits, optionally wrapped in parentheses)
        # - [\s.-]\d{3}[\s.-] : middle 3 digits separated by space, dot, or dash
        # - \d{4}$ : last 4 digits
        # Accepts: 1234567890, (123) 456-7890, +1 (123) 456.7890, etc.
        return bool(re.fullmatch(r"^(\+\d{1,2}\s)?\(?\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}$", phone))

    def save_store(self, name: str, phone: str):
        if not self.validate_phone(phone):
            return {"error": "invalid_phone_format"}

        self.db.save_store(name, phone)
        return {"status": "saved", "name": name}

    def get_store(self, name: str, passphrase: str):
        if passphrase != PASSCODE:
            return {"error": "invalid_passphrase"}

        result = self.db.get_store(name)

        if not result:
            return {"error": "not_found"}

        return {"name": result[0], "phone": result[1]}