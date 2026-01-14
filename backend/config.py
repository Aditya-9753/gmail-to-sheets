"""
Configuration Module
Centralized configuration for Gmail to Sheets automation
"""
import os
from dotenv import load_dotenv

# Load .env file
load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


class Config:
    """Application configuration"""
    
    # ============ Google API Scopes ============
    SCOPES = [
        "https://www.googleapis.com/auth/gmail.readonly",  # Read Gmail
        "https://www.googleapis.com/auth/gmail.modify",     # Mark as read
        "https://www.googleapis.com/auth/spreadsheets",    # Write to Sheets
    ]

    # ============ Google Sheets Configuration ============
    # Get from environment variable (REQUIRED)
    SPREADSHEET_ID = os.getenv("SPREADSHEET_ID")

    if not SPREADSHEET_ID or SPREADSHEET_ID.strip() == "":
        raise RuntimeError(
            "\n" + "="*60 + "\n"
            "❌ SPREADSHEET_ID is missing!\n"
            "\n"
            "Create a .env file in the backend folder with:\n"
            "    SPREADSHEET_ID=your_google_sheet_id_here\n"
            "\n"
            "Get the ID from your Google Sheet URL:\n"
            "https://docs.google.com/spreadsheets/d/YOUR_SHEET_ID/edit\n"
            "="*60
        )

    # Sheet tab name and range
    SHEET_NAME = "EmailLog"
    SHEET_RANGE = f"{SHEET_NAME}!A:D"

    # ============ File Paths ============
    CREDENTIALS_FILE = os.path.join(BASE_DIR, "credentials", "credentials.json")
    TOKEN_FILE = os.path.join(BASE_DIR, "credentials", "token.json")
    PROCESSED_IDS_FILE = os.path.join(BASE_DIR, "data", "processed_ids.json")

    # ============ Processing Settings ============
    MAX_EMAILS_PER_RUN = 50  # Limit to avoid timeouts
    MARK_AS_READ = True       # Mark processed emails as read

    # ============ Logging Configuration ============
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE = os.path.join(BASE_DIR, "logs", "gmail_to_sheets.log")


# ============ Ensure Required Directories Exist ============
os.makedirs(os.path.dirname(Config.CREDENTIALS_FILE), exist_ok=True)
os.makedirs(os.path.dirname(Config.PROCESSED_IDS_FILE), exist_ok=True)
os.makedirs(os.path.dirname(Config.LOG_FILE), exist_ok=True)

# ============ Check Credentials File Exists ============
if not os.path.exists(Config.CREDENTIALS_FILE):
    raise RuntimeError(
        "\n" + "="*60 + "\n"
        "❌ credentials.json not found!\n"
        "\n"
        "Download OAuth 2.0 credentials from Google Cloud Console:\n"
        "1. Go to: https://console.cloud.google.com/\n"
        "2. Enable Gmail API and Google Sheets API\n"
        "3. Create OAuth 2.0 credentials (Desktop app)\n"
        "4. Download and save as: backend/credentials/credentials.json\n"
        "\n"
        f"Expected location: {Config.CREDENTIALS_FILE}\n"
        "="*60
    )

# ============ Create Empty State File if Missing ============
if not os.path.exists(Config.PROCESSED_IDS_FILE):
    with open(Config.PROCESSED_IDS_FILE, "w", encoding="utf-8") as f:
        f.write("[]")

