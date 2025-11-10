# Zoom Transcript Extractor

A Python tool to automatically download and convert Zoom Cloud Recording transcripts to markdown format. The tool checks for new recordings, avoids duplicates, and organizes files into markdown and VTT subdirectories.

## Features

- 🔐 Server-to-Server OAuth authentication with Zoom API
- 📥 Automatic download of transcript files from Zoom Cloud Recordings
- 📝 Converts VTT transcripts to clean markdown format
- 🔍 Detects and skips already downloaded recordings
- 📊 Preserves meeting metadata (title, date, duration, host, participants)
- 📁 Organizes files into separate markdown and VTT folders
- 💬 Interactive CLI for specifying output directories
- ⚡ Handles pagination for large recording libraries

## Prerequisites

- Python 3.7 or higher
- A Zoom account with Cloud Recording enabled
- Zoom Server-to-Server OAuth app credentials

## Installation

1. **Clone or download this repository**

```bash
git clone <repository-url>
cd Zoom-Transcript-Extractor
```

2. **Install required Python packages**

```bash
pip install -r requirements.txt
```

Or install packages individually:

```bash
pip install requests python-dotenv webvtt-py
```

3. **Set up Zoom API credentials**

See the "Getting Zoom API Credentials" section below.

## Getting Zoom API Credentials

To use this tool, you need to create a Server-to-Server OAuth app in the Zoom Marketplace:

1. Go to [Zoom Marketplace](https://marketplace.zoom.us/develop/create)
2. Click "Create" and select "Server-to-Server OAuth"
3. Fill in the required information:
   - App name: "Transcript Extractor" (or any name you prefer)
   - Company name: Your name/organization
   - Developer email: Your email address
4. Click "Create"
5. On the app's page, navigate to the "Scopes" tab and add these scopes:
   - `recording:read:admin` - View all user recordings
   - `recording:read:list_recording_files:admin` - List recording files
6. Go to the "App Credentials" tab and copy:
   - Account ID
   - Client ID
   - Client Secret
7. Activate the app (toggle in the top right)

## Configuration

1. **Create a `.env` file in the project root directory**

```bash
cp env.template .env
```

2. **Edit the `.env` file and add your Zoom API credentials**

```env
ZOOM_ACCOUNT_ID=your_account_id_here
ZOOM_CLIENT_ID=your_client_id_here
ZOOM_CLIENT_SECRET=your_client_secret_here
```

Replace the placeholder values with your actual credentials from the Zoom Marketplace.

## Usage

Run the tool from the command line:

```bash
python main.py
```

The tool will:

1. Prompt you for a destination directory where transcripts should be saved
2. Create two subdirectories:
   - `markdown/` - for converted markdown files
   - `vtt/` - for original VTT transcript files
3. Connect to the Zoom API
4. Fetch all cloud recordings from the past 30 days
5. Check for recordings that haven't been downloaded yet
6. Download and convert new transcripts
7. Display a summary of the operation

### Example Session

```
==============================================================
Zoom Transcript Extractor
==============================================================

Where would you like to save the transcript files?
(Enter the full path to the destination directory)

Destination path: ~/Documents/zoom-transcripts

Created directory: /Users/username/Documents/zoom-transcripts

Output directories:
  Markdown files: /Users/username/Documents/zoom-transcripts/markdown
  VTT files: /Users/username/Documents/zoom-transcripts/vtt

Scanning for existing transcripts...
Found 0 existing recording(s)

Connecting to Zoom API...
Fetching cloud recordings...
Found 5 total recording(s) in Zoom

Processing recordings...
------------------------------------------------------------

Processing: Weekly Team Meeting
  Date: 2024-11-05T15:00:00Z
  Duration: 45 minutes
  Downloading transcript...
  ✓ Saved VTT: 2024-11-05_Weekly_Team_Meeting.vtt
  ✓ Saved Markdown: 2024-11-05_Weekly_Team_Meeting.md

==============================================================
Summary
==============================================================
Total recordings in Zoom: 5
Already downloaded: 0
Newly downloaded: 3

Files saved to:
  /Users/username/Documents/zoom-transcripts
==============================================================
```

## Output Format

### Markdown Files

Each markdown file contains:

- Meeting title as header
- Meeting metadata section:
  - Date and time
  - Duration
  - Host email
  - Participants (if available)
  - Recording ID and Meeting ID
- Full transcript with timestamps
- Speaker names (if detected in transcript)

### Example Markdown Output

```markdown
# Weekly Team Meeting

## Meeting Information

**Date:** November 05, 2024 at 03:00 PM UTC
**Duration:** 45 minutes
**Host:** host@company.com
**Recording ID:** abc123xyz
**Meeting ID:** 123456789

---

## Transcript

**[00:00:00]**

Welcome everyone to our weekly team meeting.

**[00:00:15]**

**John Smith:**
Let's start with project updates...
```

## Troubleshooting

### "Missing required Zoom API credentials"

Make sure you have created a `.env` file in the project root with all three required credentials:
- `ZOOM_ACCOUNT_ID`
- `ZOOM_CLIENT_ID`
- `ZOOM_CLIENT_SECRET`

### "Failed to authenticate with Zoom API"

Check that:
1. Your credentials are correct
2. Your Zoom app is activated
3. You have granted the required scopes (`recording:read:admin`)

### "No recordings found"

This could mean:
- You don't have any cloud recordings in the past 30 days
- Cloud recording is not enabled on your Zoom account
- Your API credentials don't have permission to access recordings

### "No transcript available"

Some recordings may not have transcripts if:
- Audio transcription was not enabled for the meeting
- The meeting was too short
- The audio quality was insufficient for transcription

## File Organization

The tool creates the following structure in your chosen directory:

```
destination-directory/
├── markdown/
│   ├── 2024-11-05_Weekly_Team_Meeting.md
│   ├── 2024-11-06_Project_Review.md
│   └── ...
└── vtt/
    ├── 2024-11-05_Weekly_Team_Meeting.vtt
    ├── 2024-11-06_Project_Review.vtt
    └── ...
```

## Duplicate Detection

The tool automatically detects previously downloaded recordings by:

1. Scanning existing markdown files in the output directory
2. Extracting Recording IDs from the metadata
3. Skipping any recordings that match existing IDs

This means you can safely run the tool multiple times without creating duplicate files.

## Limitations

- Currently fetches recordings from the past 30 days (this can be modified in the code)
- Downloads only the first transcript file if multiple are available
- Requires Server-to-Server OAuth (JWT apps are deprecated by Zoom)

## Dependencies

- `requests` - HTTP library for API calls
- `python-dotenv` - Environment variable management
- `webvtt-py` - VTT file parsing

## License

This project is provided as-is for personal and educational use.

## Contributing

Feel free to submit issues, fork the repository, and create pull requests for any improvements.

## Support

For issues related to:
- Zoom API: Check [Zoom API Documentation](https://developers.zoom.us/docs/api/)
- This tool: Open an issue in the repository

---

**Note:** This tool is not affiliated with or endorsed by Zoom Video Communications, Inc.

