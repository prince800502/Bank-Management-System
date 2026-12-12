import json
import random
import string
from pathlib import Path
from flask import Flask, request, jsonify, send_file

app = Flask(__name__)


class Bank:
    database = Path("data.json")
    data = []

    @classmethod
    def load(cls):
        if cls.database.exists() and cls.database.stat().st_size > 0:
            try:
                with open(cls.database, "r", encoding="utf-8") as fs:
                    cls.data = json.load(fs)
            except Exception as err:
                print(f"An error occurred: {err}")
                cls.data = []
        else:
            cls.data = []

    @classmethod
    def __update(cls):
        with open(cls.database, "w", encoding="utf-8") as fs:
            json.dump(cls.data, fs, indent=4)

    @classmethod
    def __accountgenerate(cls):
        existing = {acc["AccountNo."] for acc in cls.data}
        while True:
            alpha = random.choices(string.ascii_letters, k=3)
            num = random.choices(string.digits, k=3)
            spchar = random.choices("!@#$%^&*", k=1)
            acc_id = alpha + num + spchar
            random.shuffle(acc_id)
            code = "".join(acc_id)
            if code not in existing:
                return code

    @classmethod
    def find_user(cls, accnumber: str, pin: str):
        cls.load()
        for user in cls.data:
            if user["AccountNo."] == accnumber.strip() and user["Pin"] == pin.strip():
                return user
        return None

    def create_account(self, name: str, age: int, email: str, pin: str):
        Bank.load()
        if not name.strip():
            return False, "Name is required."
        if age < 18 or len(pin) != 4 or not pin.isdigit():
            return False, "Sorry, you cannot create an account (Must be 18+ with a 4-digit numeric PIN)."
        if "@" not in email or "." not in email:
            return False, "Please provide a valid email address."

        info = {
            "Name": name.strip(),
            "Age": int(age),
            "Email": email.strip(),
            "Pin": pin,
            "AccountNo.": Bank.__accountgenerate(),
            "Balance": 0,
        }
        Bank.data.append(info)
        Bank.__update()
        return True, info

    def deposit_money(self, accnumber: str, pin: str, amount: float):
        user = Bank.find_user(accnumber, pin)
        if not user:
            return False, "No Data Found (Invalid Account Number or PIN)."
        if amount > 10000 or amount <= 0:
            return False, "Sorry, you can only deposit above ₹0 and up to ₹10,000."

        user["Balance"] += amount
        Bank.__update()
        return True, f"Amount Deposited Successfully! New Balance: ₹{user['Balance']:,.2f}"

    def withdraw_money(self, accnumber: str, pin: str, amount: float):
        user = Bank.find_user(accnumber, pin)
        if not user:
            return False, "No Data Found (Invalid Account Number or PIN)."
        if amount <= 0:
            return False, "Withdrawal amount must be greater than ₹0."
        if user["Balance"] < amount:
            return False, f"Insufficient Balance (Available: ₹{user['Balance']:,.2f})."

        user["Balance"] -= amount
        Bank.__update()
        return True, f"Amount Withdrew Successfully! Remaining Balance: ₹{user['Balance']:,.2f}"

    def show_details(self, accnumber: str, pin: str):
        user = Bank.find_user(accnumber, pin)
        if not user:
            return False, "No Data Found (Invalid Account Number or PIN)."
        return True, user

    def update_details(self, accnumber: str, pin: str, new_name: str, new_email: str, new_pin: str):
        user = Bank.find_user(accnumber, pin)
        if not user:
            return False, "No Data Found (Invalid Account Number or PIN)."

        if new_name.strip():
            user["Name"] = new_name.strip()
        if new_email.strip():
            if "@" not in new_email or "." not in new_email:
                return False, "Invalid email format."
            user["Email"] = new_email.strip()
        if new_pin.strip():
            if len(new_pin.strip()) != 4 or not new_pin.strip().isdigit():
                return False, "New PIN must be exactly 4 digits."
            user["Pin"] = new_pin.strip()

        Bank.__update()
        return True, "Details Updated Successfully!"

    def delete_account(self, accnumber: str, pin: str):
        user = Bank.find_user(accnumber, pin)
        if not user:
            return False, "No Data Found (Invalid Account Number or PIN)."

        Bank.data.remove(user)
        Bank.__update()
        return True, "Account Deleted Successfully."


bank = Bank()


# ==================== ROUTES ====================

@app.route("/")
def home():
    return send_file("index.html")


@app.route("/api/create", methods=["POST"])
def api_create():
    payload = request.json
    ok, result = bank.create_account(
        payload.get("name", ""),
        int(payload.get("age", 0)),
        payload.get("email", ""),
        payload.get("pin", ""),
    )
    return jsonify({"success": ok, "data" if ok else "message": result})


@app.route("/api/deposit", methods=["POST"])
def api_deposit():
    payload = request.json
    ok, msg = bank.deposit_money(
        payload.get("acc", ""),
        payload.get("pin", ""),
        float(payload.get("amount", 0)),
    )
    return jsonify({"success": ok, "message": msg})


@app.route("/api/withdraw", methods=["POST"])
def api_withdraw():
    payload = request.json
    ok, msg = bank.withdraw_money(
        payload.get("acc", ""),
        payload.get("pin", ""),
        float(payload.get("amount", 0)),
    )
    return jsonify({"success": ok, "message": msg})


@app.route("/api/details", methods=["POST"])
def api_details():
    payload = request.json
    ok, result = bank.show_details(payload.get("acc", ""), payload.get("pin", ""))
    return jsonify({"success": ok, "data" if ok else "message": result})


@app.route("/api/update", methods=["POST"])
def api_update():
    payload = request.json
    ok, msg = bank.update_details(
        payload.get("acc", ""),
        payload.get("pin", ""),
        payload.get("new_name", ""),
        payload.get("new_email", ""),
        payload.get("new_pin", ""),
    )
    return jsonify({"success": ok, "message": msg})


@app.route("/api/delete", methods=["POST"])
def api_delete():
    payload = request.json
    ok, msg = bank.delete_account(payload.get("acc", ""), payload.get("pin", ""))
    return jsonify({"success": ok, "message": msg})


if __name__ == "__main__":
    Bank.load()
    print("Treasure Bank Server running at http://127.0.0.1:5000")
    app.run(debug=True, port=5000)