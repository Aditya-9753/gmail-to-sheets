"""
Main FastAPI Application
Provides REST API endpoints for Gmail to Sheets automation
"""
import logging
import logging.handlers
from datetime import datetime
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from src.gmail_service import GmailService
from src.sheets_service import SheetsService
from src.email_parser import EmailParser
from src.state_manager import StateManager
from config import Config

# ============ Configure Logging (Bonus Feature) ============
def setup_logging():
    """Configure comprehensive logging with file and console output"""
    # Create logger
    logger = logging.getLogger()
    logger.setLevel(getattr(logging, Config.LOG_LEVEL))
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_formatter = logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    console_handler.setFormatter(console_formatter)
    
    # File handler with rotation (Bonus Feature)
    file_handler = logging.handlers.RotatingFileHandler(
        Config.LOG_FILE,
        maxBytes=5*1024*1024,  # 5MB
        backupCount=5,
        encoding='utf-8'
    )
    file_handler.setLevel(logging.DEBUG)
    file_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    file_handler.setFormatter(file_formatter)
    
    # Add handlers
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    
    return logger

# Setup logging
logger = setup_logging()
logger.info("="*60)
logger.info("Gmail to Sheets API Starting")
logger.info("="*60)

# ============ FastAPI App ============
app = FastAPI(
    title="Gmail to Sheets API",
    description="Automated email logging from Gmail to Google Sheets",
    version="1.0.0"
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def health():
    """Health check endpoint"""
    return {
        "status": "running",
        "service": "Gmail to Sheets API",
        "version": "1.0.0"
    }


@app.get("/stats")
def get_stats():
    """
    Get statistics about processed emails
    
    Returns:
        dict: Statistics including processed count and sheet rows
    """
    try:
        processed_count = StateManager.get_count()
        
        # Try to get sheet row count
        try:
            gmail = GmailService()
            sheets = SheetsService(gmail.creds)
            sheet_rows = sheets.get_row_count()
        except Exception as e:
            logger.error(f"Failed to get sheet row count: {e}")
            sheet_rows = None
        
        return {
            "processed_emails": processed_count,
            "sheet_rows": sheet_rows,
            "last_checked": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Error getting stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/sync")
def sync_emails():
    """
    Sync unread emails from Gmail to Google Sheets
    
    This endpoint:
    1. Fetches unread emails from Gmail inbox
    2. Checks which ones haven't been processed yet (duplicate prevention)
    3. Parses email data (sender, subject, date, content)
    4. Appends new emails to Google Sheet
    5. Marks processed emails as read in Gmail
    6. Updates processing state to prevent re-processing
    
    Returns:
        dict: Sync results including counts and details
    """
    start_time = datetime.now()
    logger.info("="*60)
    logger.info("Starting email synchronization...")
    logger.info(f"Timestamp: {start_time.isoformat()}")
    
    try:
        # Initialize services
        logger.info("Initializing Gmail service...")
        gmail = GmailService()
        
        logger.info("Initializing Sheets service...")
        sheets = SheetsService(gmail.creds)
        
        # Load processed state
        logger.info("Loading processing state...")
        processed_ids = StateManager.load()
        logger.info(f"Previously processed: {len(processed_ids)} emails")
        
        # Fetch unread emails
        logger.info("Fetching unread emails from Gmail...")
        unread_messages = gmail.fetch_unread()
        
        if not unread_messages:
            logger.info("No unread emails found")
            return {
                "status": "success",
                "message": "No unread emails to process",
                "synced": 0,
                "skipped": 0,
                "total_found": 0
            }
        
        logger.info(f"Found {len(unread_messages)} unread email(s)")
        
        # Process emails
        synced_count = 0
        skipped_count = 0
        errors = []
        
        for message in unread_messages:
            msg_id = message["id"]
            
            # Check if already processed (duplicate prevention)
            if msg_id in processed_ids:
                logger.debug(f"Skipping already processed email: {msg_id}")
                skipped_count += 1
                continue
            
            try:
                # Get full message details
                logger.info(f"Processing email {synced_count + 1}/{len(unread_messages) - skipped_count}: {msg_id}")
                full_message = gmail.get_message(msg_id)
                
                # Parse email data
                row_data = EmailParser.parse_message(full_message)
                logger.info(f"  Subject: {row_data[1]}")
                logger.info(f"  From: {row_data[0]}")
                
                # Append to sheet
                sheets.append(row_data)
                logger.info(f"  ✓ Added to Google Sheet")
                
                # Mark as read
                gmail.mark_read(msg_id)
                logger.info(f"  ✓ Marked as read")
                
                # Save to state
                StateManager.save(msg_id)
                logger.info(f"  ✓ Saved to processing state")
                
                synced_count += 1
                
            except Exception as e:
                logger.error(f"Error processing email {msg_id}: {e}", exc_info=True)
                errors.append({"msg_id": msg_id, "error": str(e)})
                # Continue processing other emails
        
        # Calculate duration
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        logger.info("-"*60)
        logger.info(f"Synchronization complete!")
        logger.info(f"  Total found: {len(unread_messages)}")
        logger.info(f"  Successfully synced: {synced_count}")
        logger.info(f"  Skipped (already processed): {skipped_count}")
        logger.info(f"  Errors: {len(errors)}")
        logger.info(f"  Duration: {duration:.2f} seconds")
        logger.info("="*60)
        
        result = {
            "status": "success",
            "synced": synced_count,
            "skipped": skipped_count,
            "total_found": len(unread_messages),
            "errors": len(errors),
            "duration_seconds": round(duration, 2),
            "timestamp": end_time.isoformat()
        }
        
        if errors:
            result["error_details"] = errors
        
        return result
        
    except Exception as e:
        logger.error(f"Critical error during synchronization: {e}", exc_info=True)
        logger.info("="*60)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/preview")
def preview_sheet():
    """
    Preview the Google Sheet contents
    
    Returns:
        dict: First 10 rows from the sheet
    """
    try:
        logger.info("Fetching sheet preview...")
        gmail = GmailService()
        sheets = SheetsService(gmail.creds)
        rows = sheets.preview(max_rows=10)
        
        return {
            "status": "success",
            "row_count": len(rows),
            "rows": rows
        }
    except Exception as e:
        logger.error(f"Error fetching preview: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/reset-state")
def reset_processing_state():
    """
    Reset processing state (USE WITH CAUTION!)
    This will cause all emails to be re-processed on next sync
    
    Returns:
        dict: Reset confirmation
    """
    try:
        logger.warning("⚠️ Processing state reset requested!")
        StateManager.reset()
        return {
            "status": "success",
            "message": "Processing state reset. All emails will be re-processed on next sync.",
            "warning": "This action cannot be undone!"
        }
    except Exception as e:
        logger.error(f"Error resetting state: {e}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    logger.info("Starting Uvicorn server...")
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")

