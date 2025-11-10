"""
Zoom API client for fetching cloud recordings and transcripts.
Handles OAuth 2.0 authentication with authorization code flow.
"""

import requests
import webbrowser
import json
import os
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs, urlencode


class OAuthCallbackHandler(BaseHTTPRequestHandler):
    """HTTP request handler for OAuth callback."""
    
    authorization_code = None
    
    def do_GET(self):
        """Handle GET request for OAuth callback."""
        # Parse the authorization code from the URL
        query_components = parse_qs(urlparse(self.path).query)
        
        if 'code' in query_components:
            OAuthCallbackHandler.authorization_code = query_components['code'][0]
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(b"""
                <html>
                <head><title>Authorization Successful</title></head>
                <body>
                    <h1>Authorization Successful!</h1>
                    <p>You can close this window and return to the terminal.</p>
                </body>
                </html>
            """)
        else:
            self.send_response(400)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(b"""
                <html>
                <head><title>Authorization Failed</title></head>
                <body>
                    <h1>Authorization Failed</h1>
                    <p>No authorization code received.</p>
                </body>
                </html>
            """)
    
    def log_message(self, format, *args):
        """Suppress log messages."""
        pass


class ZoomAPIClient:
    """Client for interacting with Zoom API using OAuth 2.0."""
    
    BASE_URL = "https://api.zoom.us/v2"
    AUTH_URL = "https://zoom.us/oauth/authorize"
    TOKEN_URL = "https://zoom.us/oauth/token"
    TOKEN_FILE = ".zoom_tokens.json"
    
    def __init__(self, client_id: str, client_secret: str, redirect_uri: str):
        """
        Initialize Zoom API client.
        
        Args:
            client_id: Zoom OAuth Client ID
            client_secret: Zoom OAuth Client Secret
            redirect_uri: Redirect URI for OAuth callback
        """
        self.client_id = client_id
        self.client_secret = client_secret
        self.redirect_uri = redirect_uri
        self.access_token = None
        self.refresh_token = None
        self.token_expiry = None
        
        # Try to load existing tokens
        self._load_tokens()
    
    def _load_tokens(self):
        """Load tokens from file if they exist."""
        if os.path.exists(self.TOKEN_FILE):
            try:
                with open(self.TOKEN_FILE, 'r') as f:
                    data = json.load(f)
                    self.access_token = data.get('access_token')
                    self.refresh_token = data.get('refresh_token')
                    expiry_str = data.get('token_expiry')
                    if expiry_str:
                        self.token_expiry = datetime.fromisoformat(expiry_str)
            except Exception as e:
                print(f"Warning: Could not load tokens: {e}")
    
    def _save_tokens(self):
        """Save tokens to file."""
        try:
            data = {
                'access_token': self.access_token,
                'refresh_token': self.refresh_token,
                'token_expiry': self.token_expiry.isoformat() if self.token_expiry else None
            }
            with open(self.TOKEN_FILE, 'w') as f:
                json.dump(data, f)
        except Exception as e:
            print(f"Warning: Could not save tokens: {e}")
    
    def _get_authorization_code(self) -> str:
        """
        Get authorization code by opening browser and running local server.
        
        Returns:
            Authorization code string
        """
        # Build authorization URL
        params = {
            'response_type': 'code',
            'client_id': self.client_id,
            'redirect_uri': self.redirect_uri
        }
        auth_url = f"{self.AUTH_URL}?{urlencode(params)}"
        
        print("\n" + "=" * 60)
        print("ZOOM AUTHORIZATION REQUIRED")
        print("=" * 60)
        print("\nOpening your browser for Zoom authorization...")
        print("If the browser doesn't open automatically, visit this URL:")
        print(f"\n{auth_url}\n")
        
        # Open browser
        webbrowser.open(auth_url)
        
        # Start local server to receive callback
        server = HTTPServer(('localhost', 8080), OAuthCallbackHandler)
        
        print("Waiting for authorization...")
        print("(This will happen automatically when you approve in the browser)")
        
        # Handle one request (the callback)
        server.handle_request()
        
        if OAuthCallbackHandler.authorization_code:
            print("✓ Authorization received!\n")
            return OAuthCallbackHandler.authorization_code
        else:
            raise Exception("Failed to receive authorization code")
    
    def _exchange_code_for_token(self, code: str):
        """
        Exchange authorization code for access token.
        
        Args:
            code: Authorization code
        """
        data = {
            'grant_type': 'authorization_code',
            'code': code,
            'redirect_uri': self.redirect_uri
        }
        
        response = requests.post(
            self.TOKEN_URL,
            auth=(self.client_id, self.client_secret),
            data=data
        )
        response.raise_for_status()
        
        token_data = response.json()
        self.access_token = token_data['access_token']
        self.refresh_token = token_data['refresh_token']
        expires_in = token_data.get('expires_in', 3600)
        self.token_expiry = datetime.now() + timedelta(seconds=expires_in)
        
        self._save_tokens()
    
    def _refresh_access_token(self):
        """Refresh the access token using refresh token."""
        if not self.refresh_token:
            raise Exception("No refresh token available")
        
        data = {
            'grant_type': 'refresh_token',
            'refresh_token': self.refresh_token
        }
        
        response = requests.post(
            self.TOKEN_URL,
            auth=(self.client_id, self.client_secret),
            data=data
        )
        response.raise_for_status()
        
        token_data = response.json()
        self.access_token = token_data['access_token']
        self.refresh_token = token_data['refresh_token']
        expires_in = token_data.get('expires_in', 3600)
        self.token_expiry = datetime.now() + timedelta(seconds=expires_in)
        
        self._save_tokens()
    
    def _get_access_token(self) -> str:
        """
        Get a valid access token, refreshing if necessary.
        
        Returns:
            Access token string
        """
        # If we have a token and it's not expired, use it
        if self.access_token and self.token_expiry:
            if datetime.now() < self.token_expiry - timedelta(minutes=5):
                return self.access_token
        
        # Try to refresh if we have a refresh token
        if self.refresh_token:
            try:
                self._refresh_access_token()
                return self.access_token
            except:
                pass  # Fall through to re-authorize
        
        # Need to authorize
        code = self._get_authorization_code()
        self._exchange_code_for_token(code)
        return self.access_token
    
    def _get_headers(self) -> Dict[str, str]:
        """
        Get headers with valid access token.
        
        Returns:
            Dictionary of headers for API requests
        """
        token = self._get_access_token()
        return {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
    
    def get_cloud_recordings(self, user_id: str = "me", from_date: Optional[str] = None) -> List[Dict]:
        """
        Get all cloud recordings for a user.
        
        Args:
            user_id: User ID or 'me' for authenticated user
            from_date: Start date in YYYY-MM-DD format (defaults to 30 days ago)
        
        Returns:
            List of recording objects with metadata
        """
        if not from_date:
            # Default to 30 days ago
            from_date = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
        
        all_recordings = []
        next_page_token = None
        
        while True:
            url = f"{self.BASE_URL}/users/{user_id}/recordings"
            params = {
                "from": from_date,
                "page_size": 300
            }
            
            if next_page_token:
                params["next_page_token"] = next_page_token
            
            try:
                response = requests.get(url, headers=self._get_headers(), params=params)
                response.raise_for_status()
                
                data = response.json()
                meetings = data.get('meetings', [])
                all_recordings.extend(meetings)
                
                next_page_token = data.get('next_page_token')
                if not next_page_token:
                    break
                
            except requests.exceptions.RequestException as e:
                # Try to get more detailed error information
                error_detail = str(e)
                try:
                    if hasattr(e, 'response') and e.response is not None:
                        error_json = e.response.json()
                        error_detail = f"{str(e)} - {error_json.get('message', '')}"
                except:
                    pass
                print(f"Warning: Error fetching recordings: {error_detail}")
                break
        
        return all_recordings
    
    def download_transcript(self, download_url: str, output_path: str) -> bool:
        """
        Download a transcript file from Zoom.
        
        Args:
            download_url: URL to download the transcript
            output_path: Path to save the transcript file
        
        Returns:
            True if successful, False otherwise
        """
        try:
            # Add access token to download URL
            token = self._get_access_token()
            if '?' in download_url:
                download_url = f"{download_url}&access_token={token}"
            else:
                download_url = f"{download_url}?access_token={token}"
            
            response = requests.get(download_url)
            response.raise_for_status()
            
            with open(output_path, 'wb') as f:
                f.write(response.content)
            
            return True
        
        except requests.exceptions.RequestException as e:
            print(f"Error downloading transcript: {str(e)}")
            return False
    
    def extract_meeting_metadata(self, meeting: Dict) -> Dict:
        """
        Extract relevant metadata from a meeting object.
        
        Args:
            meeting: Meeting object from Zoom API
        
        Returns:
            Dictionary with cleaned metadata
        """
        metadata = {
            'recording_id': meeting.get('uuid', 'unknown'),
            'meeting_id': meeting.get('id', 'unknown'),
            'topic': meeting.get('topic', 'Untitled Meeting'),
            'start_time': meeting.get('start_time', ''),
            'duration': meeting.get('duration', 0),
            'host_email': meeting.get('host_email', 'unknown'),
            'total_size': meeting.get('total_size', 0),
            'recording_count': meeting.get('recording_count', 0),
            'participants': []
        }
        
        # Try to extract participant information if available
        participant_list = meeting.get('participant_audio_files', [])
        for participant in participant_list:
            if 'file_name' in participant:
                # Extract name from audio file name
                name = participant['file_name'].replace('_', ' ').replace('.m4a', '')
                if name not in metadata['participants']:
                    metadata['participants'].append(name)
        
        return metadata
    
    def find_transcript_files(self, meeting: Dict) -> List[Dict]:
        """
        Find transcript files in a meeting's recording files.
        
        Args:
            meeting: Meeting object from Zoom API
        
        Returns:
            List of transcript file objects
        """
        transcript_files = []
        recording_files = meeting.get('recording_files', [])
        
        for file in recording_files:
            file_type = file.get('file_type', '')
            if file_type == 'TRANSCRIPT' or file.get('recording_type') == 'audio_transcript':
                transcript_files.append({
                    'download_url': file.get('download_url'),
                    'file_size': file.get('file_size', 0),
                    'recording_start': file.get('recording_start', ''),
                    'recording_end': file.get('recording_end', '')
                })
        
        return transcript_files
