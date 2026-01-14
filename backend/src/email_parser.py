"""
Email Parser Module
Extracts and formats email data for Google Sheets
Handles plain text, HTML emails, and multipart messages
"""
import base64
import re
from datetime import datetime
from bs4 import BeautifulSoup
import html2text


class EmailParser:
    """Parses Gmail API message objects into structured data"""
    
    @staticmethod
    def parse_message(msg):
        """
        Parse a Gmail API message object into a list suitable for Google Sheets
        
        Args:
            msg: Gmail API message object (full format)
            
        Returns:
            List: [From, Subject, Date, Content]
        """
        payload = msg.get("payload", {})
        headers = payload.get("headers", [])
        
        # Extract header values
        sender = EmailParser._get_header(headers, "From")
        subject = EmailParser._get_header(headers, "Subject")
        date_str = EmailParser._get_header(headers, "Date")
        
        # Format date for better readability
        formatted_date = EmailParser._format_date(date_str)
        
        # Extract email body
        body = EmailParser._extract_body(payload)
        
        # Clean and limit body length (Sheets cells have limits)
        clean_body = EmailParser._clean_text(body)
        
        return [sender, subject, formatted_date, clean_body]
    
    @staticmethod
    def _get_header(headers, name):
        """Extract a specific header value by name"""
        for header in headers:
            if header.get("name") == name:
                return header.get("value", "")
        return ""
    
    @staticmethod
    def _format_date(date_str):
        """
        Convert email date string to readable format
        Example: "Mon, 14 Jan 2026 22:30:00 +0530" -> "2026-01-14 22:30:00"
        """
        if not date_str:
            return ""
        
        try:
            # Parse various date formats
            # Gmail dates are typically RFC 2822 format
            from email.utils import parsedate_to_datetime
            dt = parsedate_to_datetime(date_str)
            return dt.strftime("%Y-%m-%d %H:%M:%S")
        except:
            # If parsing fails, return original
            return date_str
    
    @staticmethod
    def _extract_body(payload):
        """
        Extract email body from payload
        Handles plain text, HTML, and multipart messages
        """
        # Try to get body from different locations
        body = ""
        
        # Check if payload has parts (multipart message)
        if "parts" in payload:
            body = EmailParser._get_body_from_parts(payload["parts"])
        else:
            # Single part message
            body = EmailParser._decode_body(payload.get("body", {}))
        
        # If still empty, use snippet
        if not body:
            body = payload.get("snippet", "")
        
        return body
    
    @staticmethod
    def _get_body_from_parts(parts):
        """Recursively extract body from multipart message"""
        for part in parts:
            mime_type = part.get("mimeType", "")
            
            # Prefer plain text
            if mime_type == "text/plain":
                decoded = EmailParser._decode_body(part.get("body", {}))
                if decoded:
                    return decoded
        
        # If no plain text, try HTML
        for part in parts:
            mime_type = part.get("mimeType", "")
            
            if mime_type == "text/html":
                html_content = EmailParser._decode_body(part.get("body", {}))
                if html_content:
                    return EmailParser._html_to_text(html_content)
            
            # Recursive check for nested parts
            if "parts" in part:
                nested_body = EmailParser._get_body_from_parts(part["parts"])
                if nested_body:
                    return nested_body
        
        return ""
    
    @staticmethod
    def _decode_body(body_data):
        """Decode base64 encoded email body"""
        data = body_data.get("data", "")
        if not data:
            return ""
        
        try:
            # Gmail uses URL-safe base64 encoding
            decoded_bytes = base64.urlsafe_b64decode(data)
            return decoded_bytes.decode("utf-8", errors="ignore")
        except Exception as e:
            return ""
    
    @staticmethod
    def _html_to_text(html_content):
        """
        Convert HTML email to plain text (Bonus Feature)
        Uses html2text for better formatting preservation
        """
        try:
            # Method 1: html2text (preserves some structure)
            h = html2text.HTML2Text()
            h.ignore_links = False
            h.ignore_images = True
            h.body_width = 0  # Don't wrap lines
            text = h.handle(html_content)
            return text.strip()
        except:
            # Fallback: BeautifulSoup
            try:
                soup = BeautifulSoup(html_content, "html.parser")
                return soup.get_text(separator="\n", strip=True)
            except:
                return html_content
    
    @staticmethod
    def _clean_text(text):
        """
        Clean and normalize text for Google Sheets
        - Remove excessive whitespace
        - Limit length to avoid Sheet cell limits
        - Remove special characters that might break formatting
        """
        if not text:
            return ""
        
        # Remove excessive newlines
        text = re.sub(r'\n{3,}', '\n\n', text)
        
        # Remove excessive spaces
        text = re.sub(r' {2,}', ' ', text)
        
        # Trim whitespace
        text = text.strip()
        
        # Limit length (Google Sheets cell limit is 50,000 characters)
        MAX_LENGTH = 5000  # Reasonable limit for readability
        if len(text) > MAX_LENGTH:
            text = text[:MAX_LENGTH] + "... [truncated]"
        
        return text
