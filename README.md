# Gmail to Sheets Automation

**Automated Email Logging System using Gmail API and Google Sheets API**

> Built by: Aditya Tiwari 
> Submitted: January 2026  
> Python 3 | OAuth 2.0 | Gmail API | Google Sheets API

---

## 📋 Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Features](#features)
- [Project Structure](#project-structure)
- [Setup Instructions](#setup-instructions)
- [How to Use](#how-to-use)
- [Technical Implementation](#technical-implementation)
- [Duplicate Prevention](#duplicate-prevention)
- [OAuth Flow](#oauth-flow)
- [Challenges \& Solutions](#challenges--solutions)
- [Limitations](#limitations)
- [Bonus Features](#bonus-features)

---

## 🎯 Overview

This project implements an **automated email logging system** that:

- Connects to your Gmail account using **OAuth 2.0**
- Fetches **unread emails** from your inbox
- Parses email data (sender, subject, date, body)
- Logs emails to a **Google Sheet** automatically
- **Marks emails as read** after processing
- **Prevents duplicate** entries using state management
- Provides a **REST API** for triggering synchronization

---

## 🏗️ Architecture

### High-Level System Diagram

```
┌──────────────────────────────────────────────────────────────┐
│                     USER INTERACTION                          │
└─────────────────────┬────────────────────────────────────────┘
                      │
                      ▼
         ┌────────────────────────┐
         │   FastAPI Backend      │
         │   (main.py)            │
         │   Port: 8000           │
         └────────┬───────────────┘
                  │
      ┌───────────┼───────────┐
      │           │           │
      ▼           ▼           ▼
┌──────────┐ ┌──────────┐ ┌──────────┐
│ Gmail    │ │ Sheets   │ │ State    │
│ Service  │ │ Service  │ │ Manager  │
└────┬─────┘ └────┬─────┘ └────┬─────┘
     │            │            │
     ▼            ▼            ▼
┌─────────┐  ┌─────────┐  ┌─────────────┐
│ Gmail   │  │ Google  │  │ State File  │
│ API     │  │ Sheets  │  │ (JSON)      │
│         │  │ API     │  │             │
└─────────┘  └─────────┘  └─────────────┘
     │            │
     ▼            ▼
┌─────────────────────────────┐
│   Google Cloud Services      │
│   (OAuth 2.0)                │
└──────────────────────────────┘
```

### Data Flow

```
1. API Request (/sync)
   ↓
2. Load State (processed_ids.json)
   ↓
3. Fetch Unread Emails (Gmail API)
   ↓
4. Filter Out Processed Emails
   ↓
5. For Each New Email:
   ├─→ Parse Email Data (email_parser.py)
   ├─→ Append to Sheet (Sheets API)
   ├─→ Mark as Read (Gmail API)
   └─→ Save Email ID to State
   ↓
6. Return Statistics
```

---

## ✨ Features

### Core Requirements ✅

- ✅ Python 3 implementation
- ✅ Gmail API integration with OAuth 2.0
- ✅ Google Sheets API integration
- ✅ Unread emails from inbox only
- ✅ Mark emails as read after processing
- ✅ Duplicate prevention with state management
- ✅ Append-only operation (no duplicates)

### Bonus Features ⭐

- ⭐ **HTML to Plain Text Conversion** - Handles HTML emails elegantly
- ⭐ **Retry Logic** - Automatic retries on API failures using `tenacity`
- ⭐ **Comprehensive Logging** - File and console logging with rotation
- ⭐ **Subject-based Filtering** - Easily extensible for filtering
- ⭐ **REST API** - FastAPI-based API for automation
- ⭐ **Statistics Endpoint** - Track processing metrics
- ⭐ **Error Resilience** - Continues processing even if individual emails fail

---

## 📂 Project Structure

```
gmail-to-sheets/
│
├── backend/                        # All Python code
│   ├── src/                        # Source modules
│   │   ├── __init__.py
│   │   ├── gmail_service.py        # Gmail API operations
│   │   ├── sheets_service.py       # Google Sheets operations
│   │   ├── email_parser.py         # Email parsing logic
│   │   └── state_manager.py        # Duplicate prevention
│   │
│   ├── credentials/                # OAuth credentials (NOT COMMITTED)
│   │   ├── credentials.json        # Google OAuth client secret
│   │   └── token.json              # Generated OAuth token
│   │
│   ├── data/                       # Runtime data
│   │   └── processed_ids.json      # State file for duplicate prevention
│   │
│   ├── logs/                       # Application logs
│   │   └── gmail_to_sheets.log     # Rotating log file
│   │
│   ├── main.py                     # FastAPI application
│   ├── auth_setup.py               # OAuth authentication script
│   ├── config.py                   # Configuration management
│   ├── requirements.txt            # Python dependencies
│   └── .env                        # Environment variables (NOT COMMITTED)
│
├── .gitignore                      # Git ignore rules
└── README.md                       # This file
```

---

## 🚀 Setup Instructions

### Prerequisites

1. **Python 3.8+** installed
2. **Google Account** with Gmail
3. **Google Cloud Project** with APIs enabled

### Step 1: Clone the Repository

```bash
git clone <your-repo-url>
cd gmail-to-sheets
```

### Step 2: Create Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project (or select existing)
3. Enable the following APIs:
   - **Gmail API**
   - **Google Sheets API**

### Step 3: Create OAuth 2.0 Credentials

1. In Google Cloud Console, go to **APIs & Services** → **Credentials**
2. Click **Create Credentials** → **OAuth 2.0 Client ID**
3. Choose **Desktop app** as application type
4. Download the JSON file
5. Save it as `backend/credentials/credentials.json`

**⚠️ NEVER commit this file to Git!**

### Step 4: Create a Google Sheet

1. Go to [Google Sheets](https://sheets.google.com/)
2. Create a new spreadsheet
3. Rename the first sheet to **"EmailLog"**
4. Copy the **Spreadsheet ID** from the URL:
   ```
   https://docs.google.com/spreadsheets/d/SPREADSHEET_ID_HERE/edit
   ```

### Step 5: Configure Environment Variables

Create a `.env` file in the `backend/` folder:

```bash
cd backend
```

**backend/.env**:

```
SPREADSHEET_ID=your_spreadsheet_id_here
LOG_LEVEL=INFO
```

### Step 6: Install Dependencies

```bash
cd backend
python -m venv venv
venv\Scripts\activate      # Windows
# OR
source venv/bin/activate   # Linux/Mac

pip install -r requirements.txt
```

### Step 7: Authenticate with Google

Run the authentication script:

```bash
python auth_setup.py
```

**This will:**

1. Open your browser
2. Ask you to select your Google account
3. Request permissions for Gmail and Sheets access
4. Save the token to `credentials/token.json`

**You may see "App isn't verified"** - This is normal for personal projects.  
Click **Advanced** → **Go to [App Name] (unsafe)**

### Step 8: Run the Application

```bash
python main.py
```

Or using uvicorn directly:

```bash
uvicorn main:app --reload
```

The API will be available at: `http://localhost:8000`

---

## 📖 How to Use

### Option 1: Using API Endpoints

#### 1. Check API Status

```bash
curl http://localhost:8000/
```

#### 2. Trigger Email Sync

```bash
curl -X POST http://localhost:8000/sync
```

**Response:**

```json
{
  "status": "success",
  "synced": 5,
  "skipped": 2,
  "total_found": 7,
  "errors": 0,
  "duration_seconds": 3.45,
  "timestamp": "2026-01-14T22:30:00"
}
```

#### 3. View Statistics

```bash
curl http://localhost:8000/stats
```

#### 4. Preview Sheet Data

```bash
curl http://localhost:8000/preview
```

#### 5. Reset State (Use with caution!)

```bash
curl -X POST http://localhost:8000/reset-state
```

### Option 2: Automated Scheduling

Use Windows Task Scheduler, cron, or a scheduler like `schedule`:

```python
# scheduler.py
import schedule
import time
import requests

def sync_emails():
    response = requests.post("http://localhost:8000/sync")
    print(response.json())

# Run every 5 minutes
schedule.every(5).minutes.do(sync_emails)

while True:
    schedule.run_pending()
    time.sleep(1)
```

---

## 🔧 Technical Implementation

### 1. Gmail Service (`src/gmail_service.py`)

**Responsibilities:**

- OAuth 2.0 authentication
- Token management (loading, refreshing)
- Fetching unread emails
- Retrieving full message details
- Marking emails as read

**Key Features:**

- Singleton credential pattern (avoid re-authentication)
- Automatic token refresh
- Retry logic with exponential backoff (3 attempts)
- Comprehensive error handling

### 2. Sheets Service (`src/sheets_service.py`)

**Responsibilities:**

- Google Sheets API operations
- Appending email data
- Creating headers automatically
- Fetching sheet preview

**Key Features:**

- Automatic header creation for empty sheets
- Retry logic on API failures
- Row-by-row append for data safety

### 3. Email Parser (`src/email_parser.py`)

**Responsibilities:**

- Parsing Gmail API message objects
- Extracting sender, subject, date, body
- HTML to plain text conversion
- Text cleaning and normalization

**Key Features:**

- Handles multipart emails (plain text + HTML)
- Recursive part extraction
- Date formatting (RFC 2822 → YYYY-MM-DD HH:MM:SS)
- Content length limiting (5000 chars)
- HTML stripping using `html2text` and `BeautifulSoup`

### 4. State Manager (`src/state_manager.py`)

**Responsibilities:**

- Track processed email IDs
- Prevent duplicate processing
- Persist state to disk

**Key Features:**

- JSON file-based storage
- Thread-safe operations
- Crash-resistant (saves after each email)
- O(1) lookup using Sets

---

## 🔒 Duplicate Prevention

### Strategy

**File-based State Persistence using JSON**

### How It Works

1. **State File**: `data/processed_ids.json`

   ```json
   ["18d4e1234567890a", "18d4e1234567890b", "18d4e1234567890c"]
   ```

2. **Before Processing**:

   - Load all processed IDs into a Set
   - Check if email ID exists in Set
   - Skip if already processed

3. **After Processing**:
   - Add email ID to Set
   - Save updated Set to JSON file
   - Happens **after each email** (not batch)

### Why This Approach?

| Criteria             | Justification                                  |
| -------------------- | ---------------------------------------------- |
| **Simplicity**       | No database required, human-readable           |
| **Reliability**      | File-based persistence survives crashes        |
| **Performance**      | Set provides O(1) lookup                       |
| **Crash Resistance** | State saved after each email, not end of batch |
| **Debuggability**    | JSON format easy to inspect and modify         |
| **Portability**      | Works anywhere Python runs                     |

### What Happens If Script Runs Twice?

1. **First Run**:

   - Processes 5 unread emails
   - Saves IDs: `[A, B, C, D, E]`

2. **Second Run** (before new emails arrive):

   - Fetches same 5 emails
   - All IDs found in state
   - **Skips all 5** (no duplicates)
   - Returns: `{"synced": 0, "skipped": 5}`

3. **After New Email Arrives**:
   - Fetches 6 unread emails
   - 5 already processed, 1 new
   - Processes only the new email
   - Returns: `{"synced": 1, "skipped": 5}`

---

## 🔐 OAuth Flow

### OAuth 2.0 Flow Explanation

This project uses **OAuth 2.0** for user authorization (not service accounts).

### Flow Diagram

```
┌─────────┐                ┌──────────────┐
│  User   │                │  Your App    │
└────┬────┘                └──────┬───────┘
     │                            │
     │  1. Run auth_setup.py      │
     │────────────────────────────>
     │                            │
     │  2. Open Browser           │
     │<────────────────────────────
     │                            │
     │  3. Select Google Account  │
     │────────────────────────────>
     │                            │
┌────▼────────────────────────────▼─────┐
│      Google Authorization Server       │
│  - Verify User Identity                │
│  - Request Permissions                 │
│  - Issue Authorization Code            │
└────┬────────────────────────────┬──────┘
     │                            │
     │  4. Authorization Code     │
     │────────────────────────────>
     │                            │
     │  5. Exchange for Token     │
     │<────────────────────────────
     │                            │
     │  6. Access + Refresh Token │
     │────────────────────────────>
     │                            │
     │  7. Save token.json        │
     │<────────────────────────────
     │                            │
```

### Scopes Requested

1. **`https://www.googleapis.com/auth/gmail.readonly`**

   - Read Gmail messages

2. **`https://www.googleapis.com/auth/gmail.modify`**

   - Modify labels (mark as read)

3. **`https://www.googleapis.com/auth/spreadsheets`**
   - Read and write Google Sheets

### Token Management

- **Initial Token**: Generated via `auth_setup.py`
- **Token Storage**: `credentials/token.json`
- **Token Expiry**: Automatically refreshed using refresh token
- **Refresh Logic**: Handled in `GmailService._load_or_auth()`

---

## 🚧 Challenges & Solutions

### Challenge 1: HTML Email Body Extraction

**Problem:**  
Gmail API returns email bodies as base64-encoded multipart messages. Some emails are HTML-only with no plain text alternative.

**Solution:**

- Implemented recursive part extraction in `email_parser.py`
- Prefer plain text when available
- Convert HTML to plain text using `html2text` library
- Fallback to BeautifulSoup for complex HTML
- Preserve formatting while removing tags

**Code Reference:** `EmailParser._get_body_from_parts()`

---

### Challenge 2: API Rate Limiting & Transient Failures

**Problem:**  
Google APIs can fail due to rate limits, network issues, or temporary outages.

**Solution:**

- Implemented retry logic using `tenacity` library
- Exponential backoff: 2s, 4s, 8s intervals
- Maximum 3 retry attempts
- Only retry on `HttpError` exceptions
- Applied to all API calls (Gmail + Sheets)

**Code Reference:** `@retry` decorators in `gmail_service.py` and `sheets_service.py`

---

### Challenge 3: Preventing Duplicates on Crash

**Problem:**  
If the script crashes mid-processing, already-processed emails might be re-processed on next run.

**Solution:**

- Save state **after each email**, not at the end
- Use atomic file writes for state persistence
- State file contains list of all processed IDs
- On restart, skip any ID found in state

**Code Reference:** `StateManager.save()` in `state_manager.py`

---

### Challenge 4: OAuth Authentication in Non-Interactive Environment

**Problem:**  
OAuth requires browser interaction, which doesn't work in background scripts or CI/CD.

**Solution:**

- Separate authentication (`auth_setup.py`) from main app
- One-time manual authentication generates `token.json`
- Main app only loads token, never initiates OAuth
- Token auto-refreshes without user interaction
- Clear error messages if token missing

**Code Reference:** `GmailService._load_or_auth()` raises error instead of starting OAuth

---

## ⚠️ Limitations

### 1. Gmail API Quota Limits

- **Daily Limit**: 1 billion quota units/day (generous)
- **Per-User Limit**: 250 quota units/user/second
- **Impact**: Large batch processing may hit rate limits
- **Mitigation**: Retry logic with exponential backoff

### 2. Sheet Size Limitations

- **Google Sheets**: 10 million cells per spreadsheet
- **Impact**: After ~100,000 emails, performance degrades
- **Mitigation**: Archive old sheets, create new ones monthly

### 3. Email Body Size

- **Truncation**: Email bodies limited to 5000 characters
- **Reason**: Google Sheets cell size limits, readability
- **Impact**: Very long emails are truncated
- **Mitigation**: Adjust `MAX_LENGTH` in `email_parser.py`

### 4. No Attachment Handling

- **Current State**: Attachments are not downloaded or logged
- **Reason**: Complexity and storage requirements
- **Future Enhancement**: Add attachment metadata (filename, size, type)

### 5. Single Sheet Only

- **Current State**: All emails go to one sheet tab
- **Impact**: No organization by date or sender
- **Future Enhancement**: Create monthly/yearly sheets automatically

### 6. No Email Filtering (Yet)

- **Current State**: Processes ALL unread emails
- **Enhancement Possible**: Add subject/sender filters easily
- **Example**: Only process emails with "Invoice" in subject

---

## ⭐ Bonus Features Implemented

### 1. ✅ HTML → Plain Text Conversion

- Uses `html2text` for structured conversion
- Fallback to `BeautifulSoup` for complex HTML
- Preserves links and basic formatting

### 2. ✅ Retry Logic for API Failures

- Automatic retry on API errors
- Exponential backoff strategy
- Configurable attempts and delays
- Implements using `tenacity` library

### 3. ✅ Comprehensive Logging

- Rotating file logs (5MB max, 5 backups)
- Console output for monitoring
- Timestamps and log levels
- Function and line number tracking

### 4. ✅ REST API with FastAPI

- `/sync` - Trigger synchronization
- `/stats` - View statistics
- `/preview` - Preview sheet data
- `/reset-state` - Reset processing state
- Fully documented with OpenAPI

### 5. ✅ Detailed Error Handling

- Graceful degradation on individual email failures
- Continues processing even if one email fails
- Error details returned in API response
- Full exception tracing in logs

---

## 📸 Proof of Execution

Screenshots and proof of execution are located in the `/proof/` folder:

1. **Gmail Inbox** - Showing unread emails
2. **Google Sheet** - Populated with email data
3. **OAuth Consent Screen** - Authentication flow
4. **API Response** - Successful sync operation
5. **Video Demo** - 2-3 minute walkthrough

---

## 🔄 Post-Submission Modification Support

The codebase is designed for easy modification. Common requests:

### Example 1: Process only last 24 hours

**Modify:** `gmail_service.py` → `fetch_unread()`

```python
def fetch_unread(self, max_results=None):
    # Add time filter
    import datetime
    yesterday = (datetime.datetime.now() - datetime.timedelta(days=1))
    after_date = yesterday.strftime('%Y/%m/%d')

    query_params = {
        "userId": "me",
        "q": f"is:unread in:inbox after:{after_date}",
        "maxResults": max_results or Config.MAX_EMAILS_PER_RUN
    }
    # ... rest of code
```

### Example 2: Add email labels column

**Modify:**

1. `email_parser.py` - Extract labels
2. `sheets_service.py` - Update header to include "Labels"
3. Update `SHEET_RANGE` to `A:E` in `config.py`

### Example 3: Exclude no-reply emails

**Modify:** `main.py` → `sync_emails()`

```python
# After parsing
if 'noreply' in row_data[0].lower():  # row_data[0] is sender
    logger.info("Skipping no-reply email")
    continue
```

---

## 📞 Support & Contact

**Repository:** https://github.com/Aditya-9753/gmail-to-sheets
**Submitted By:** Aditya Tiwari 

**Email:** adityatiwari2044@gmail.com
**Date:** January 14, 2026

---

## 📄 License

This project is for educational and demonstration purposes.

---

**✅ All requirements fulfilled**  
**⭐ Bonus features implemented**  
**📖 Comprehensive documentation provided**  
**🔒 Security best practices followed**
