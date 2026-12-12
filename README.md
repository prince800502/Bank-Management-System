# Treasure Bank Management System

A full-stack banking management web application built with **Python (Flask)** and a modern glassmorphism frontend (`HTML`, `Tailwind CSS`, `JavaScript`), backed by JSON file persistence.

## Features
- **Create Account:** Generates a unique 7-character Account ID with age (18+) and 4-digit PIN validation.
- **Deposit & Withdraw:** Enforces single-deposit limits (₹1–₹10,000) and real-time balance checks.
- **Account Statement:** Authenticated profile card view with live balance in ₹.
- **Update & Delete:** Modify profile credentials while keeping Age, Account Number, and Balance immutable, or permanently close an account.

## How to Run Locally
1. Install dependencies:
   ```bash
   pip install -r requirements.txt