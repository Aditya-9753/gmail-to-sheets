"""
Google Sheets Service Module
Handles all Google Sheets API operations
Includes retry logic for API failures (Bonus Feature)
"""
import logging
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from config import Config

# Configure logging
logger = logging.getLogger(__name__)


class SheetsService:
    """Handles Google Sheets API operations"""
    
    def __init__(self, creds):
        """
        Initialize Sheets service
        
        Args:
            creds: Google OAuth credentials
        """
        self.service = build("sheets", "v4", credentials=creds)
        logger.info("Sheets service initialized successfully")
        
        # Ensure the sheet has proper headers
        self._ensure_headers()
    
    def _ensure_headers(self):
        """
        Ensure the sheet has headers in the first row
        Creates headers if sheet is empty
        """
        try:
            # Check if sheet exists and has headers
            result = self.service.spreadsheets().values().get(
                spreadsheetId=Config.SPREADSHEET_ID,
                range=f"{Config.SHEET_NAME}!A1:D1"
            ).execute()
            
            values = result.get('values', [])
            
            # If empty or no headers, add them
            if not values or len(values) == 0:
                logger.info("Sheet is empty, adding headers...")
                self._create_headers()
            else:
                logger.info("Sheet headers already exist")
                
        except HttpError as error:
            # If sheet doesn't exist, it will be created on first append
            logger.warning(f"Could not check headers: {error}")
            logger.info("Headers will be added on first data append")
    
    def _create_headers(self):
        """Create header row in the sheet"""
        headers = [["From", "Subject", "Date", "Content"]]
        
        try:
            self.service.spreadsheets().values().update(
                spreadsheetId=Config.SPREADSHEET_ID,
                range=f"{Config.SHEET_NAME}!A1:D1",
                valueInputOption="RAW",
                body={"values": headers}
            ).execute()
            logger.info("Headers created successfully")
        except HttpError as error:
            logger.error(f"Failed to create headers: {error}")

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(HttpError),
        reraise=True
    )
    def append(self, row):
        """
        Append a row of email data to the sheet (with retry logic)
        
        Args:
            row: List of email data [from, subject, date, content]
        """
        try:
            logger.debug(f"Appending row to sheet: {row[1]}")  # Log subject
            
            result = self.service.spreadsheets().values().append(
                spreadsheetId=Config.SPREADSHEET_ID,
                range=Config.SHEET_RANGE,
                valueInputOption="USER_ENTERED",
                insertDataOption="INSERT_ROWS",
                body={"values": [row]}
            ).execute()
            
            logger.debug(f"Row appended successfully. Updates: {result.get('updates', {})}")
            
        except HttpError as error:
            logger.error(f"Sheets API error appending row: {error}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error appending row: {e}")
            raise

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(HttpError),
        reraise=True
    )
    def preview(self, max_rows=10):
        """
        Get a preview of the sheet data
        
        Args:
            max_rows: Maximum number of rows to return
            
        Returns:
            list: List of rows from the sheet
        """
        try:
            logger.debug("Fetching sheet preview...")
            
            result = self.service.spreadsheets().values().get(
                spreadsheetId=Config.SPREADSHEET_ID,
                range=Config.SHEET_RANGE
            ).execute()
            
            values = result.get("values", [])
            logger.debug(f"Retrieved {len(values)} rows from sheet")
            
            # Return limited rows for preview
            return values[:max_rows]
            
        except HttpError as error:
            logger.error(f"Sheets API error fetching preview: {error}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error fetching preview: {e}")
            raise
    
    def get_row_count(self):
        """
        Get the total number of rows in the sheet
        
        Returns:
            int: Number of rows
        """
        try:
            result = self.service.spreadsheets().values().get(
                spreadsheetId=Config.SPREADSHEET_ID,
                range=Config.SHEET_RANGE
            ).execute()
            
            values = result.get("values", [])
            return len(values)
            
        except HttpError as error:
            logger.error(f"Sheets API error getting row count: {error}")
            return 0

