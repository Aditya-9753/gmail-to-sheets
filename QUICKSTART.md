# Quick Start Guide

## 🚀 For the Impatient

If you want to get started FAST, follow these steps:

### 1. Install Dependencies (2 minutes)

```bash
cd backend
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 2. Get Google Credentials (5 minutes)

1. Open: https://console.cloud.google.com/
2. Create project → Enable APIs (Gmail + Sheets)
3. Create OAuth 2.0 credentials (Desktop App)
4. Download JSON → Save as `backend/credentials/credentials.json`

### 3. Create Google Sheet (1 minute)

1. Go to: https://sheets.google.com/
2. Create new sheet
3. Rename first tab to "EmailLog"
4. Copy the ID from URL (between `/d/` and `/edit`)

### 4. Configure Environment (30 seconds)

```bash
cd backend
copy .env.example .env          # Windows
# OR
# cp .env.example .env          # Linux/Mac
```

Edit `.env`:

```
SPREADSHEET_ID=paste_your_sheet_id_here
```

### 5. Authenticate (1 minute)

```bash
python auth_setup.py
```

Follow browser prompts → Allow permissions

### 6. Run! (10 seconds)

```bash
python main.py
```

In another terminal:

```bash
curl -X POST http://localhost:8000/sync
```

**Done! Check your Google Sheet for emails!** 📧 → 📊

---

## 💡 Tips

- **First run:** Will process all unread emails
- **Second run:** Skips already processed emails (no duplicates!)
- **Mark emails manually:** They won't be processed
- **Keep unread:** To test the duplicate prevention

---

## 📌 Common Issues

### Error: "SPREADSHEET_ID missing"

→ Check your `.env` file in the `backend/` folder

### Error: "credentials.json not found"

→ Download from Google Cloud Console and place in `backend/credentials/`

### Error: "OAuth not completed"

→ Run `python auth_setup.py` first

### No emails synced

→ Make sure you have UNREAD emails in your inbox

---

## 🎯 Next Steps

1. Check the main `README.md` for full documentation
2. Review the code in `backend/src/` to understand how it works
3. Add proof screenshots to `proof/` folder
4. Customize for your needs!

Happy automating! 🤖
