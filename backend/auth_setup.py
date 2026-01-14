"""
OAuth 2.0 Authentication Setup
Run this script once to authenticate with Google APIs
This will open a browser window for you to authorize the application
"""
import os
import sys
from google_auth_oauthlib.flow import InstalledAppFlow
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from config import Config


def print_banner():
    """Print a nice banner for the auth setup"""
    print("\n" + "="*70)
    print(" "*15 + "Gmail to Sheets - OAuth 2.0 Setup")
    print("="*70)
    print()


def generate_token():
    """
    Generate OAuth 2.0 token for Gmail and Sheets API access
    
    This function:
    1. Checks for existing token
    2. Refreshes if expired
    3. Opens browser for new authentication if needed
    4. Saves token to credentials/token.json
    """
    print_banner()
    
    creds = None
    
    # Check if token already exists
    if os.path.exists(Config.TOKEN_FILE):
        print(f"✓ Found existing token: {Config.TOKEN_FILE}")
        try:
            creds = Credentials.from_authorized_user_file(
                Config.TOKEN_FILE, Config.SCOPES
            )
            print("✓ Token loaded successfully")
        except Exception as e:
            print(f"⚠ Warning: Could not load token: {e}")
            creds = None
    else:
        print(f"ℹ No existing token found at: {Config.TOKEN_FILE}")
    
    # Check if credentials are valid
    if creds and creds.valid:
        print("\n" + "="*70)
        print("✓ Your credentials are already valid!")
        print("✓ No need to re-authenticate.")
        print("\nYou can now run: python main.py")
        print("="*70 + "\n")
        return
    
    # Refresh if expired
    if creds and creds.expired and creds.refresh_token:
        print("\n📝 Token expired, refreshing...")
        try:
            creds.refresh(Request())
            print("✓ Token refreshed successfully!")
        except Exception as e:
            print(f"❌ Failed to refresh token: {e}")
            print("⚠ Will need to re-authenticate...")
            creds = None
    
    # Need new authentication
    if not creds or not creds.valid:
        print("\n" + "-"*70)
        print("🔐 Starting OAuth 2.0 authentication flow...")
        print("-"*70)
        
        # Check credentials file exists
        if not os.path.exists(Config.CREDENTIALS_FILE):
            print(f"\n❌ ERROR: credentials.json not found!")
            print(f"\nExpected location: {Config.CREDENTIALS_FILE}")
            print("\n📋 To get credentials:")
            print("   1. Go to: https://console.cloud.google.com/")
            print("   2. Create a new project or select existing one")
            print("   3. Enable Gmail API and Google Sheets API")
            print("   4. Go to 'Credentials' → 'Create Credentials' → 'OAuth 2.0 Client ID'")
            print("   5. Choose 'Desktop app' as application type")
            print("   6. Download the JSON file")
            print(f"   7. Save it as: {Config.CREDENTIALS_FILE}")
            print("\n" + "="*70 + "\n")
            sys.exit(1)
        
        print(f"✓ Found credentials file: {Config.CREDENTIALS_FILE}")
        print("\n🌐 Opening browser for authentication...")
        print("\n📌 What to expect:")
        print("   1. Your browser will open automatically")
        print("   2. Select your Google account")
        print("   3. Click 'Allow' to grant permissions")
        print("   4. You may see a warning 'App isn't verified' - click 'Advanced' → 'Go to App'")
        print("   5. Grant access to:")
        print("      • Read your Gmail messages")
        print("      • Modify Gmail labels (to mark as read)")
        print("      • Access your Google Sheets")
        print("\n This is safe - you're authorizing your own app!\n")
        
        input("Press ENTER to continue...")
        
        try:
            # Start OAuth flow
            flow = InstalledAppFlow.from_client_secrets_file(
                Config.CREDENTIALS_FILE, Config.SCOPES
            )
            creds = flow.run_local_server(port=0)
            print("\n✓ Authentication successful!")
            
        except Exception as e:
            print(f"\n❌ Authentication failed: {e}")
            print("\nPlease try again or check your credentials.json file.")
            print("="*70 + "\n")
            sys.exit(1)
    
    # Save credentials
    try:
        print(f"\n💾 Saving token to: {Config.TOKEN_FILE}")
        with open(Config.TOKEN_FILE, 'w', encoding='utf-8') as token:
            token.write(creds.to_json())
        print("✓ Token saved successfully!")
    except Exception as e:
        print(f"\n❌ Failed to save token: {e}")
        print("="*70 + "\n")
        sys.exit(1)
    
    # Success message
    print("\n" + "="*70)
    print("✅ AUTHENTICATION COMPLETE!")
    print("="*70)
    print("\n✓ Your credentials are stored in: credentials/token.json")
    print("✓ This token will be used for all API calls")
    print("✓ The token will auto-refresh when expired")
    print("\n📋 Next steps:")
    print("   1. Make sure you have a .env file with SPREADSHEET_ID")
    print("   2. Run: python main.py")
    print("   3. Access the API at: http://localhost:8000")
    print("   4. Trigger sync: POST http://localhost:8000/sync")
    print("\n" + "="*70 + "\n")


if __name__ == "__main__":
    try:
        generate_token()
    except KeyboardInterrupt:
        print("\n\n⚠ Authentication cancelled by user.")
        print("="*70 + "\n")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        print("="*70 + "\n")
        sys.exit(1)
