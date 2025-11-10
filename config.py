"""
Configuration management for Zoom Transcript Extractor.
Loads and validates Zoom API credentials from environment variables.
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Configuration class for Zoom API credentials."""
    
    def __init__(self):
        """Initialize configuration and validate required credentials."""
        self.client_id = os.getenv('ZOOM_CLIENT_ID')
        self.client_secret = os.getenv('ZOOM_CLIENT_SECRET')
        self.redirect_uri = os.getenv('ZOOM_REDIRECT_URI', 'http://localhost:8080/callback')
        self.default_output_dir = os.getenv('DEFAULT_OUTPUT_DIR', '')
        
        self._validate_credentials()
    
    def _validate_credentials(self):
        """Validate that all required credentials are present."""
        missing = []
        
        if not self.client_id:
            missing.append('ZOOM_CLIENT_ID')
        if not self.client_secret:
            missing.append('ZOOM_CLIENT_SECRET')
        
        if missing:
            print("ERROR: Missing required Zoom API credentials!")
            print(f"Missing environment variables: {', '.join(missing)}")
            print("\nPlease create a .env file in the project root with your Zoom API credentials.")
            print("You can copy env.template to .env and fill in your credentials.")
            print("\nTo get Zoom API credentials:")
            print("1. Go to https://marketplace.zoom.us/develop/create")
            print("2. Create a General OAuth app (not Server-to-Server)")
            print("3. Set Redirect URL to: http://localhost:8080/callback")
            print("4. Add the 'recording:read' scope")
            print("5. Copy the Client ID and Client Secret")
            sys.exit(1)
    
    def get_credentials(self):
        """Return credentials as a dictionary."""
        return {
            'client_id': self.client_id,
            'client_secret': self.client_secret,
            'redirect_uri': self.redirect_uri,
            'default_output_dir': self.default_output_dir
        }

