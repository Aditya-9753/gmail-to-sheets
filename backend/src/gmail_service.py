"""
Gmail Service Module
Handles Gmail API authentication and operations
Includes retry logic for API failures (Bonus Feature)
"""
import os
import logging
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from config import Config

# Configure logging
logger = logging.getLogger(__name__)


class GmailService:
    """Handles Gmail API operations with OAuth 2.0 authentication"""
    
    _creds = None  # Singleton credentials to avoid re-authentication

    def __init__(self):
        """Initialize Gmail service with authentication"""
        if not GmailService._creds:
            GmailService._creds = self._load_or_auth()
        self.creds = GmailService._creds
        self.service = build("gmail", "v1", credentials=self.creds)
        logger.info("Gmail service initialized successfully")

    def _load_or_auth(self):
        """
        Load credentials from token file or trigger OAuth flow
        
        Returns:
            Credentials: Google OAuth credentials
            
        Raises:
            RuntimeError: If OAuth is not completed
        """
        creds = None
        
        # Step 1: Try loading existing token
        if os.path.exists(Config.TOKEN_FILE):
            logger.info(f"Loading credentials from {Config.TOKEN_FILE}")
            creds = Credentials.from_authorized_user_file(
                Config.TOKEN_FILE, Config.SCOPES
            )
        
        # Step 2: If valid, return immediately
        if creds and creds.valid:
            logger.info("Existing credentials are valid")
            return creds
        
        # Step 3: Refresh if expired but have refresh token
        if creds and creds.expired and creds.refresh_token:
            logger.info("Refreshing expired credentials")
            try:
                creds.refresh(Request())
                # Save refreshed credentials
                with open(Config.TOKEN_FILE, "w") as f:
                    f.write(creds.to_json())
                logger.info("Credentials refreshed successfully")
                return creds
            except Exception as e:
                logger.error(f"Failed to refresh credentials: {e}")
                # Continue to re-authentication
        
        # Step 4: No valid credentials - require manual OAuth
        # DO NOT start OAuth inside API - require manual auth_setup.py
        raise RuntimeError(
            "\n" + "="*60 + "\n"
            "❌ OAuth authentication required!\n"
            "\n"
            "Please run the following command to authenticate:\n"
            "    python auth_setup.py\n"
            "\n"
            "This will open a browser window for you to authorize the app.\n"
            "="*60
        )

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(HttpError),
        reraise=True
    )
    def fetch_unread(self, max_results=None):
        """
        Fetch unread emails from inbox (with retry logic - Bonus Feature)
        
        Args:
            max_results: Maximum number of emails to fetch (default: all)
            
        Returns:
            list: List of message objects with 'id' and 'threadId'
        """
        try:
            logger.info("Fetching unread emails...")
            query_params = {
                "userId": "me",
                "q": "is:unread in:inbox",  # Only inbox unread emails
                "maxResults": max_results or Config.MAX_EMAILS_PER_RUN
            }
            
            result = self.service.users().messages().list(**query_params).execute()
            messages = result.get("messages", [])
            
            logger.info(f"Found {len(messages)} unread email(s)")
            return messages
            
        except HttpError as error:
            logger.error(f"Gmail API error fetching unread emails: {error}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error fetching unread emails: {e}")
            raise

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(HttpError),
        reraise=True
    )
    def get_message(self, msg_id):
        """
        Get full message details by ID (with retry logic)
        
        Args:
            msg_id: Gmail message ID
            
        Returns:
            dict: Full message object with headers and payload
        """
        try:
            logger.debug(f"Fetching message details for ID: {msg_id}")
            message = self.service.users().messages().get(
                userId="me",
                id=msg_id,
                format="full"  # Get full message with body
            ).execute()
            return message
            
        except HttpError as error:
            logger.error(f"Gmail API error fetching message {msg_id}: {error}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error fetching message {msg_id}: {e}")
            raise

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(HttpError),
        reraise=True
    )
    def mark_read(self, msg_id):
        """
        Mark an email as read (with retry logic)
        
        Args:
            msg_id: Gmail message ID to mark as read
        """
        try:
            if Config.MARK_AS_READ:
                logger.debug(f"Marking message {msg_id} as read")
                self.service.users().messages().modify(
                    userId="me",
                    id=msg_id,
                    body={"removeLabelIds": ["UNREAD"]}
                ).execute()
                logger.debug(f"Message {msg_id} marked as read")
            else:
                logger.debug("MARK_AS_READ is disabled, skipping")
                
        except HttpError as error:
            logger.error(f"Gmail API error marking message {msg_id} as read: {error}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error marking message {msg_id} as read: {e}")
            raise

