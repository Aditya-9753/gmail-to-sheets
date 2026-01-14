"""
State Manager Module
Manages processed email IDs to prevent duplicate processing

**Duplicate Prevention Strategy:**
- Stores Gmail message IDs in a JSON file (processed_ids.json)
- Before processing an email, checks if its ID exists in the set
- After successful processing, adds the ID to the set
- Uses a Set data structure for O(1) lookup performance
- Persists to disk after each email to prevent data loss on crashes

**Why This Approach:**
1. Simple and reliable - JSON files are human-readable and easy to debug
2. No external database needed - reduces dependencies
3. Fast lookups - Set provides constant time complexity
4. Crash-resistant - State saved after each email, not batch
5. Easy to reset - Just delete the JSON file to reprocess all emails
"""
import json
import os
import logging
from threading import Lock
from config import Config

# Configure logging
logger = logging.getLogger(__name__)


class StateManager:
    """
    Manages state of processed emails to prevent duplicates
    Thread-safe implementation for potential future concurrent processing
    """
    
    _lock = Lock()  # Thread safety for concurrent access
    
    @staticmethod
    def load():
        """
        Load the set of processed email IDs from disk
        
        Returns:
            set: Set of previously processed Gmail message IDs
        """
        with StateManager._lock:
            if not os.path.exists(Config.PROCESSED_IDS_FILE):
                logger.info("No state file found, starting fresh")
                return set()
            
            try:
                with open(Config.PROCESSED_IDS_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    processed_set = set(data)
                    logger.info(f"Loaded {len(processed_set)} processed email IDs from state")
                    return processed_set
            except json.JSONDecodeError as e:
                logger.error(f"Corrupt state file, starting fresh: {e}")
                return set()
            except Exception as e:
                logger.error(f"Error loading state file: {e}")
                return set()
    
    @staticmethod
    def save(msg_id):
        """
        Add a message ID to the processed set and persist to disk
        
        Args:
            msg_id: Gmail message ID to mark as processed
            
        Note:
            This method saves after EACH email to prevent data loss
            If the script crashes, already-processed emails won't be re-processed
        """
        with StateManager._lock:
            try:
                # Load current state
                processed_ids = StateManager.load()
                
                # Add new ID
                if msg_id in processed_ids:
                    logger.warning(f"Message ID {msg_id} already in state (should not happen)")
                    return
                
                processed_ids.add(msg_id)
                
                # Save to disk
                with open(Config.PROCESSED_IDS_FILE, "w", encoding="utf-8") as f:
                    json.dump(list(processed_ids), f, indent=2)
                
                logger.debug(f"Saved message ID {msg_id} to state. Total processed: {len(processed_ids)}")
                
            except Exception as e:
                logger.error(f"Failed to save state for message {msg_id}: {e}")
                # Don't raise - we don't want to stop processing due to state file issues
    
    @staticmethod
    def is_processed(msg_id):
        """
        Check if a message ID has been processed before
        
        Args:
            msg_id: Gmail message ID to check
            
        Returns:
            bool: True if already processed, False otherwise
        """
        processed_ids = StateManager.load()
        return msg_id in processed_ids
    
    @staticmethod
    def get_count():
        """
        Get the total number of processed emails
        
        Returns:
            int: Number of emails processed
        """
        processed_ids = StateManager.load()
        return len(processed_ids)
    
    @staticmethod
    def reset():
        """
        Reset the state (remove all processed IDs)
        Use with caution - this will cause all emails to be re-processed!
        """
        with StateManager._lock:
            try:
                if os.path.exists(Config.PROCESSED_IDS_FILE):
                    os.remove(Config.PROCESSED_IDS_FILE)
                    logger.warning("State file deleted - all emails will be re-processed on next run!")
                else:
                    logger.info("No state file to reset")
            except Exception as e:
                logger.error(f"Failed to reset state: {e}")

