"""
Zoom API client for fetching cloud recordings and transcripts.
Handles Server-to-Server OAuth authentication and API requests.
"""

import requests
import base64
from datetime import datetime, timedelta
from typing import List, Dict, Optional


class ZoomAPIClient:
    """Client for interacting with Zoom API."""
    
    BASE_URL = "https://api.zoom.us/v2"
    TOKEN_URL = "https://zoom.us/oauth/token"
    
    def __init__(self, account_id: str, client_id: str, client_secret: str):
        """
        Initialize Zoom API client.
        
        Args:
            account_id: Zoom Account ID
            client_id: Zoom Client ID
            client_secret: Zoom Client Secret
        """
        self.account_id = account_id
        self.client_id = client_id
        self.client_secret = client_secret
        self.access_token = None
        self.token_expiry = None
    
    def _get_access_token(self) -> str:
        """
        Get access token using Server-to-Server OAuth.
        
        Returns:
            Access token string
        
        Raises:
            Exception: If authentication fails
        """
        # Check if we have a valid token
        if self.access_token and self.token_expiry:
            if datetime.now() < self.token_expiry:
                return self.access_token
        
        # Create authorization header
        credentials = f"{self.client_id}:{self.client_secret}"
        encoded_credentials = base64.b64encode(credentials.encode()).decode()
        
        headers = {
            "Authorization": f"Basic {encoded_credentials}",
            "Content-Type": "application/x-www-form-urlencoded"
        }
        
        data = {
            "grant_type": "account_credentials",
            "account_id": self.account_id
        }
        
        try:
            response = requests.post(self.TOKEN_URL, headers=headers, data=data)
            response.raise_for_status()
            
            token_data = response.json()
            self.access_token = token_data['access_token']
            # Set expiry to 5 minutes before actual expiry for safety
            expires_in = token_data.get('expires_in', 3600)
            self.token_expiry = datetime.now() + timedelta(seconds=expires_in - 300)
            
            return self.access_token
        
        except requests.exceptions.RequestException as e:
            raise Exception(f"Failed to authenticate with Zoom API: {str(e)}")
    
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
                print(f"Warning: Error fetching recordings: {str(e)}")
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
            response = requests.get(download_url, headers=self._get_headers())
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

