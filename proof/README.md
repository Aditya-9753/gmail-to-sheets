# Proof of Execution

This folder contains proof that the Gmail to Sheets automation system works as intended.

## Required Evidence

### 1. Screenshots

Please include the following screenshots:

#### a) Gmail Inbox Screenshot

- **Filename:** `01_gmail_inbox.png`
- **Must Show:**
  - Several unread emails in your inbox
  - Gmail interface clearly visible
  - Date/time visible (can blur personal content)

#### b) Google Sheet Screenshot

- **Filename:** `02_google_sheet_populated.png`
- **Must Show:**
  - Google Sheet with "EmailLog" tab
  - At least 5 rows of email data
  - Columns: From, Subject, Date, Content
  - Sheet URL in browser (can blur ID if needed)

#### c) OAuth Consent Screen

- **Filename:** `03_oauth_consent.png`
- **Must Show:**
  - Google OAuth authorization screen
  - Requested permissions visible
  - Your email (can be blurred)

#### d) API Sync Response

- **Filename:** `04_api_sync_response.png`
- **Must Show:**
  - POST request to /sync endpoint
  - JSON response with synced count
  - Timestamp and statistics

#### e) State File

- **Filename:** `05_state_file.png`
- **Must Show:**
  - Contents of processed_ids.json
  - Multiple email IDs stored

### 2. Video Demo

- **Filename:** `demo_video.mp4` (or .webm)
- **Duration:** 2-3 minutes
- **Must Include:**

  1. **Introduction** (10s)

     - Your name
     - Project overview

  2. **Gmail Setup** (20s)

     - Show unread emails in Gmail
     - Point out which ones will be processed

  3. **Running the Script** (30s)

     - Show terminal/console
     - Run auth_setup.py (if not already authenticated)
     - Start main.py
     - Trigger /sync endpoint

  4. **Data Flow Explanation** (40s)

     - Show API response
     - Explain duplicate prevention
     - Point out state file

  5. **Results** (30s)

     - Open Google Sheet
     - Show new rows added
     - Verify data matches emails

  6. **Re-run Demo** (30s)
     - Trigger /sync again
     - Show that duplicates are prevented
     - Display "skipped" count in response

### 3. Log Files (Optional)

- **Filename:** `gmail_to_sheets.log`
- **Content:** Sample log output showing successful run

---

## Submission Checklist

- [ ] Gmail inbox screenshot (01_gmail_inbox.png)
- [ ] Google Sheet screenshot (02_google_sheet_populated.png)
- [ ] OAuth consent screenshot (03_oauth_consent.png)
- [ ] API sync response screenshot (04_api_sync_response.png)
- [ ] State file screenshot (05_state_file.png)
- [ ] Video demo (demo_video.mp4)
- [ ] (Optional) Log file sample

---

## Notes

- You can blur/redact personal information (email addresses, subjects, content)
- Screenshots should be clear and readable
- Video should have audio explanation OR text overlays
- All proof must be from YOUR implementation running on YOUR machine
- Timestamps should be visible in screenshots/video

---

## Example File Structure

```
proof/
├── README.md                       # This file
├── 01_gmail_inbox.png
├── 02_google_sheet_populated.png
├── 03_oauth_consent.png
├── 04_api_sync_response.png
├── 05_state_file.png
├── demo_video.mp4
└── gmail_to_sheets.log             # Optional
```
