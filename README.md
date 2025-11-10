# Zoom Transcript Extractor

A Python tool to automatically download and convert Zoom Cloud Recording transcripts to markdown format. Perfect for creating documentation from your recorded Zoom meetings!

## What Does This Tool Do?

This tool connects to your Zoom account and:
- 📥 Downloads transcripts from your cloud recordings
- 📝 Converts them to clean, readable markdown files
- 🔍 Automatically skips transcripts you've already downloaded
- 📁 Organizes everything into easy-to-find folders
- 💾 Keeps both the original VTT files and converted markdown files

**Example Use Cases:**
- Creating meeting notes from recorded sessions
- Building a searchable library of meeting transcripts
- Archiving important discussions
- Generating documentation from planning sessions

## Features

- 🔐 Secure OAuth 2.0 authentication with Zoom
- 📥 Automatic download of transcript files from Zoom Cloud Recordings
- 📝 Converts VTT transcripts to clean markdown format
- 🔍 Smart duplicate detection (compares by topic, date, and duration)
- 📊 Preserves meeting metadata (title, date, duration, host, participants)
- 📁 Organizes files into separate `markdown/` and `vtt/` folders
- 💬 Optional default output directory (no prompts after setup)
- ⚡ Handles pagination for large recording libraries
- 🔄 Automatic token refresh (authorize once, use forever)

## Prerequisites

Before you begin, make sure you have:

- **Python 3.7 or higher** installed on your computer
  - Check by running: `python3 --version` in your terminal
  - Download from [python.org](https://www.python.org/downloads/) if needed
- **A Zoom account** with Cloud Recording enabled
  - You must have recorded meetings with transcripts available
- **Basic command line knowledge** (we'll walk you through it!)

## Quick Start Guide

### Step 1: Download the Code

**Option A: Using Git (recommended)**
```bash
git clone <repository-url>
cd Zoom-Transcript-Extractor
```

**Option B: Download ZIP**
1. Download the repository as a ZIP file
2. Extract it to a folder on your computer
3. Open Terminal (Mac) or Command Prompt (Windows)
4. Navigate to the folder: `cd path/to/Zoom-Transcript-Extractor`

### Step 2: Install Required Packages

Run this command in your terminal:

```bash
pip install -r requirements.txt
```

Or if using Python 3:
```bash
pip3 install -r requirements.txt
```

**What this does:** Installs the necessary Python libraries (requests, python-dotenv, webvtt-py)

### Step 3: Set Up Your Zoom App

You need to create a Zoom OAuth app to allow this tool to access your recordings. Don't worry - it's easier than it sounds!

1. **Go to** [Zoom App Marketplace](https://marketplace.zoom.us/develop/create)

2. **Sign in** with your Zoom account

3. **Click "Create"** and select **"General App"**

4. **Choose "User-managed app"**
   - This means the app only accesses YOUR recordings
   - You don't need admin permissions

5. **Fill in the basic information:**
   - **App Name:** `My Transcript Extractor` (or any name you like)
   - **App Type:** Select "User-level app"
   - **Company Name:** Your name or organization
   - **Developer Name:** Your name
   - **Developer Email:** Your email address

6. **Click "Create"**

7. **In the "App Credentials" section:**
   - You'll see your **Client ID** and **Client Secret**
   - **COPY THESE** - you'll need them in the next step
   - Keep them private (like passwords)

8. **In the "Redirect URL for OAuth" section:**
   - Click "+ Add"
   - Enter: `http://localhost:8080/callback`
   - Click "Add"
   - This tells Zoom where to send you after authorization

9. **In the "Scopes" section:**
   - Click "+ Add Scopes"
   - Search for: `recording`
   - Find and check: **"View all user recordings"** (`recording:read`)
   - Click "Done"

10. **Activate your app:**
    - Look for a toggle switch at the top right
    - Set it to "Activated"
    - You might need to set it as "Unlisted" first

**✅ Done!** Your Zoom app is ready to use.

### Step 4: Configure Your Credentials

1. **Copy the template file:**
   ```bash
   cp env.template .env
   ```

2. **Edit the `.env` file:**
   
   Open it with any text editor (TextEdit on Mac, Notepad on Windows, or:
   ```bash
   nano .env
   ```

3. **Add your credentials:**
   ```env
   ZOOM_CLIENT_ID=paste_your_client_id_here
   ZOOM_CLIENT_SECRET=paste_your_client_secret_here
   ```
   
   Replace the placeholder text with the actual Client ID and Client Secret you copied from Zoom.

4. **Optional: Set a default output directory**
   
   Add this line to skip the prompt every time:
   ```env
   DEFAULT_OUTPUT_DIR=~/Documents/zoom-transcripts
   ```
   
   Change the path to wherever you want to save transcripts.

5. **Save the file** (Ctrl+O then Enter in nano, or just save in your text editor)

### Step 5: Run the Tool!

```bash
python main.py
```

Or if using Python 3:
```bash
python3 main.py
```

### Step 6: First-Time Authorization

**The first time you run the tool:**

1. Your web browser will open automatically
2. You'll see a Zoom authorization page
3. Click **"Authorize"** to grant access
4. The browser will show "Authorization Successful!"
5. Return to your terminal - the tool will continue automatically

**After the first time:**
- No browser needed!
- The tool remembers your authorization
- Just run `python main.py` whenever you want

---

## How It Works

### What Happens When You Run the Tool

1. **Configuration Loading**
   - Reads your Zoom credentials from `.env`
   - Checks if you've authorized before

2. **Directory Setup**
   - Uses your default directory (if set) or asks you where to save files
   - Creates `markdown/` and `vtt/` subfolders

3. **Connecting to Zoom**
   - Authenticates with Zoom using OAuth 2.0
   - First time: Opens browser for authorization
   - After that: Uses stored tokens automatically

4. **Fetching Recordings**
   - Gets list of your cloud recordings (past 30 days)
   - Checks for recordings with transcripts

5. **Smart Duplicate Detection**
   - Scans your existing markdown files
   - Compares by meeting topic, date, and duration
   - Skips any recordings you already have

6. **Downloading & Converting**
   - Downloads new transcript VTT files
   - Converts them to clean markdown format
   - Saves both VTT and markdown versions

7. **Summary**
   - Shows how many recordings were found
   - How many were downloaded
   - Where they were saved

### Example Session

```
Loading configuration...

==============================================================
Zoom Transcript Extractor
==============================================================

Using default output directory: /Users/you/Documents/zoom-transcripts

Output directories:
  Markdown files: /Users/you/Documents/zoom-transcripts/markdown
  VTT files: /Users/you/Documents/zoom-transcripts/vtt

Scanning for existing transcripts...
Found 3 existing recording(s)

Connecting to Zoom API...

Fetching cloud recordings from your account...
Found 5 total recording(s) in Zoom

Processing recordings...
------------------------------------------------------------

Skipping 'Weekly Team Meeting' - already downloaded

Processing: Project Review Session
  Date: 2024-11-08T14:00:00Z
  Duration: 60 minutes
  Downloading transcript...
  ✓ Saved VTT: 2024-11-08_Project_Review_Session.vtt
  ✓ Saved Markdown: 2024-11-08_Project_Review_Session.md

==============================================================
Summary
==============================================================
Total recordings in Zoom: 5
Already downloaded: 4
Newly downloaded: 1

Files saved to:
  /Users/you/Documents/zoom-transcripts
==============================================================
```

---

## Output Files

### File Organization

The tool creates this structure:

```
your-chosen-directory/
├── markdown/
│   ├── 2024-11-05_Weekly_Team_Meeting.md
│   ├── 2024-11-08_Project_Review_Session.md
│   └── 2024-11-10_Client_Call.md
└── vtt/
    ├── 2024-11-05_Weekly_Team_Meeting.vtt
    ├── 2024-11-08_Project_Review_Session.vtt
    └── 2024-11-10_Client_Call.vtt
```

### Markdown File Content

Each markdown file includes:

**1. Meeting Title**
```markdown
# Weekly Team Meeting
```

**2. Meeting Information**
```markdown
## Meeting Information

**Date:** November 05, 2024 at 03:00 PM UTC
**Duration:** 45 minutes
**Host:** host@company.com
**Participants:** John Smith, Jane Doe
**Recording ID:** abc123xyz
**Meeting ID:** 123456789
```

**3. Full Transcript with Timestamps**
```markdown
## Transcript

**[00:00:00]**

Welcome everyone to our weekly team meeting.

**[00:00:15]**

**John Smith:**
Let's start with the project updates...

**[00:02:30]**

**Jane Doe:**
I've finished the design mockups...
```

### VTT Files

Original VTT (Web Video Text Tracks) files are preserved in case you need them for:
- Video players that support subtitles
- Alternative processing tools
- Backup/archival purposes

---

## Smart Duplicate Detection

The tool uses an intelligent comparison method to avoid re-downloading transcripts.

### How It Works

**Compares three fields:**
1. **Meeting Topic** - The title of the meeting
2. **Meeting Date** - When the meeting started
3. **Meeting Duration** - How long it lasted

**Why this is better than just comparing Recording IDs:**
- ✅ Works even if Zoom changes internal IDs
- ✅ Accurately identifies the same meeting
- ✅ Handles meetings with similar names
- ✅ Reliable across multiple runs

### Examples

**Scenario 1: Duplicate Detection**
```
Already have: "Team Standup" on Nov 5, 2024, 15 minutes
New recording: "Team Standup" on Nov 5, 2024, 15 minutes
Result: ✓ SKIPPED (exact match)
```

**Scenario 2: Different Date**
```
Already have: "Team Standup" on Nov 5, 2024, 15 minutes
New recording: "Team Standup" on Nov 12, 2024, 15 minutes
Result: ✓ DOWNLOADED (different date)
```

**Scenario 3: Different Duration**
```
Already have: "Client Call" on Nov 5, 2024, 30 minutes
New recording: "Client Call" on Nov 5, 2024, 60 minutes
Result: ✓ DOWNLOADED (different duration - different meeting)
```

**Scenario 4: Similar Names**
```
Already have: "Project Review" on Nov 5, 2024, 45 minutes
New recording: "Project Review Q4" on Nov 5, 2024, 45 minutes
Result: ✓ DOWNLOADED (different topic)
```

---

## Configuration Options

### Environment Variables

Create a `.env` file in the project root with these options:

#### Required Settings

```env
# Your Zoom OAuth app credentials (required)
ZOOM_CLIENT_ID=your_client_id_here
ZOOM_CLIENT_SECRET=your_client_secret_here
```

#### Optional Settings

```env
# Set a default output directory (skip the prompt)
DEFAULT_OUTPUT_DIR=~/Documents/zoom-transcripts

# Override the OAuth redirect URI (advanced users only)
# ZOOM_REDIRECT_URI=http://localhost:8080/callback
```

### Default Output Directory

**Benefits of setting this:**
- No need to type the path every time you run the tool
- Faster workflow
- Consistent file organization

**How to set it:**
1. Open your `.env` file
2. Add the line: `DEFAULT_OUTPUT_DIR=~/Documents/zoom-transcripts`
3. Change the path to your preferred location
4. Save the file

**Example paths:**
- Mac: `DEFAULT_OUTPUT_DIR=~/Documents/zoom-transcripts`
- Mac (full path): `DEFAULT_OUTPUT_DIR=/Users/yourname/Documents/zoom-transcripts`
- Windows: `DEFAULT_OUTPUT_DIR=C:/Users/yourname/Documents/zoom-transcripts`

**Tips:**
- Use `~` to represent your home directory
- Use forward slashes `/` even on Windows
- The directory will be created automatically if it doesn't exist

---

## Troubleshooting

### "Missing required Zoom API credentials"

**Problem:** The tool can't find your Zoom credentials.

**Solution:**
1. Make sure you have a `.env` file in the project root
2. Check that it contains `ZOOM_CLIENT_ID` and `ZOOM_CLIENT_SECRET`
3. Verify there are no typos in the variable names
4. Make sure there are no extra spaces around the `=` sign

### "Failed to authenticate with Zoom API"

**Problem:** Can't connect to Zoom.

**Solutions to try:**
1. **Check your credentials:** Make sure Client ID and Client Secret are correct
2. **Verify app is activated:** Go to your Zoom app page and check the toggle is ON
3. **Check the scope:** Make sure you added the `recording:read` scope
4. **Verify redirect URI:** Should be `http://localhost:8080/callback` (exact match)
5. **Confirm app type:** Must be "User-level app" not account-level

### Browser doesn't open for authorization

**Problem:** No browser window appears when running the tool.

**Solution:**
1. Look in the terminal - there's a URL printed
2. Copy that URL
3. Paste it into your web browser manually
4. Complete the authorization
5. Return to the terminal - it will detect the authorization

### "No recordings found"

**Problem:** Tool says you have no recordings.

**Possible reasons:**
- You don't have any cloud recordings in the past 30 days
- Cloud recording is not enabled on your Zoom account
- Recordings exist but don't have transcripts
- Your OAuth app doesn't have the right permissions

**Solutions:**
1. Check your Zoom account settings - is cloud recording enabled?
2. Do your recordings have transcripts? (You need to enable "Audio Transcript" in Zoom)
3. Are the recordings newer than 30 days old?
4. Try recording a test meeting with transcription enabled

### "No transcript available"

**Problem:** Recording exists but has no transcript.

**Reasons:**
- Audio transcription wasn't enabled for that meeting
- The meeting was too short (less than 2-3 minutes)
- Audio quality was too poor for transcription
- Transcription is still processing (wait a few minutes)

**How to enable transcripts for future meetings:**
1. In Zoom settings, go to "Recording"
2. Enable "Cloud recording"
3. Enable "Audio transcript"
4. Enable "Smart recording" (optional but helpful)

### Port 8080 already in use

**Problem:** Error about port 8080 being unavailable.

**Solution:**
1. Close any other applications using port 8080
2. Or change the port in your `.env` file:
   ```env
   ZOOM_REDIRECT_URI=http://localhost:8081/callback
   ```
3. Update the redirect URI in your Zoom app to match

### Permission denied when creating directories

**Problem:** Can't create output directories.

**Solutions:**
1. Check you have write permissions for the specified directory
2. Try a different output directory (like your Documents folder)
3. On Mac/Linux, check folder permissions: `ls -la`
4. Don't use system directories like `/usr` or `/System`

### "Invalid client" error

**Problem:** Zoom says the client is invalid.

**Solutions:**
1. Double-check you copied the ENTIRE Client ID (it's long!)
2. Same for Client Secret - no spaces or line breaks
3. Make sure you're using credentials from your OAuth app, not a different app type
4. Verify the app is activated in the Zoom Marketplace

### Token refresh errors

**Problem:** Errors about tokens or authentication after it was working.

**Solution:**
1. Delete the `.zoom_tokens.json` file
2. Run the tool again
3. Re-authorize in the browser when prompted
4. This creates fresh tokens

---

## Advanced Usage

### Changing the Date Range

By default, the tool fetches recordings from the past 30 days. To change this:

1. Open `zoom_api.py`
2. Find this line (around line 103):
   ```python
   from_date = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
   ```
3. Change `days=30` to your preferred number (e.g., `days=90` for 3 months)

### Running on a Schedule

To automatically download new transcripts daily:

**Mac/Linux (using cron):**
```bash
# Edit crontab
crontab -e

# Add this line (runs daily at 9 AM)
0 9 * * * cd /path/to/Zoom-Transcript-Extractor && /path/to/python main.py
```

**Windows (using Task Scheduler):**
1. Open Task Scheduler
2. Create Basic Task
3. Set trigger (e.g., Daily at 9 AM)
4. Action: Start a program
5. Program: `python`
6. Arguments: `main.py`
7. Start in: `C:\path\to\Zoom-Transcript-Extractor`

### Processing Specific Date Ranges

You can modify `main.py` to accept command-line arguments for custom date ranges. This would require adding argument parsing with the `argparse` module.

---

## Security & Privacy

### What Data Is Accessed?

The tool only accesses:
- Your cloud recording list
- Transcript files from your recordings
- Basic meeting metadata (title, date, duration, host)

**It does NOT access:**
- Other people's recordings (only yours)
- Video or audio files
- Chat messages
- Participant email addresses (unless in meeting metadata)
- Account settings

### Where Are Credentials Stored?

- **OAuth credentials:** In your `.env` file (local to your computer)
- **Access tokens:** In `.zoom_tokens.json` (local to your computer)
- **Never sent anywhere** except to Zoom's official API

### Best Practices

1. **Never commit `.env` to git** - it's already in `.gitignore`
2. **Don't share your Client Secret** - treat it like a password
3. **Keep `.zoom_tokens.json` private** - also in `.gitignore`
4. **Use the app only on your personal computer** - not shared machines
5. **Revoke access** if you stop using the tool (in Zoom's Manage Apps)

---

## Limitations

- Fetches recordings from the past 30 days by default (can be changed)
- Downloads only the first transcript file if multiple formats are available
- Requires transcription to be enabled in Zoom (transcript files must exist)
- Transcript accuracy depends on Zoom's speech recognition
- Participant names in transcripts depend on how Zoom generates them

---

## System Requirements

- **Python:** 3.7 or higher
- **Operating System:** macOS, Linux, or Windows
- **Internet Connection:** Required for API calls
- **Disk Space:** Minimal (transcripts are text files, typically < 1 MB each)
- **Browser:** Any modern browser for first-time authorization

---

## Dependencies

This tool uses the following Python packages:

- **requests** (≥2.31.0) - HTTP library for Zoom API calls
- **python-dotenv** (≥1.0.0) - Loads credentials from `.env` file
- **webvtt-py** (≥0.4.6) - Parses VTT transcript files

All are automatically installed with `pip install -r requirements.txt`

---

## Support & Contributing

### Getting Help

1. **Check this README** - most questions are answered here
2. **Read error messages carefully** - they usually explain the problem
3. **Check Zoom's API status** - [status.zoom.us](https://status.zoom.us)
4. **Review Zoom API docs** - [developers.zoom.us](https://developers.zoom.us/docs/api/)
5. **Open an issue** - describe your problem with error messages

### Contributing

Contributions are welcome! Feel free to:
- Report bugs via GitHub issues
- Suggest new features
- Submit pull requests
- Improve documentation
- Share your use cases

### Feedback

If you find this tool helpful, consider:
- Starring the repository
- Sharing it with others
- Providing feedback on improvements

---

## License

This project is provided as-is for personal and educational use.

---

## Disclaimer

**This tool is not affiliated with or endorsed by Zoom Video Communications, Inc.**

The tool uses Zoom's public API with your explicit authorization. By using this tool, you agree to:
- Zoom's Terms of Service
- Zoom's API Terms of Use
- Comply with applicable data privacy laws

---

## Changelog

### Recent Updates

**v1.1** - Enhanced duplicate detection and default directory
- Added smart duplicate detection (compares topic, date, duration)
- Added default output directory support
- Improved beginner-friendly documentation

**v1.0** - OAuth 2.0 migration
- Switched from Server-to-Server OAuth to OAuth 2.0
- Added browser-based authorization flow
- Improved token management with automatic refresh

**v0.9** - Initial release
- Basic transcript download and conversion
- VTT to markdown conversion
- Simple duplicate detection

---

## Frequently Asked Questions

**Q: Do I need a paid Zoom account?**
A: You need an account with cloud recording enabled. This typically requires a paid plan (Pro, Business, or higher).

**Q: Can I download transcripts from meetings I didn't host?**
A: Only if those recordings are in YOUR Zoom cloud storage. You can't access other people's recordings.

**Q: What if my meeting doesn't have a transcript?**
A: The tool will skip it. Make sure "Audio Transcript" is enabled in your Zoom recording settings for future meetings.

**Q: Can I edit the markdown files?**
A: Yes! They're just text files. Feel free to add notes, highlights, or corrections.

**Q: Will this work for Webinars?**
A: Yes, if the webinar was recorded to the cloud and has transcripts enabled.

**Q: How often should I run the tool?**
A: Whenever you want! It only downloads new transcripts. You can run it daily, weekly, or after specific meetings.

**Q: Can I change the markdown format?**
A: Yes, by editing `transcript_converter.py`. The format is customizable.

**Q: Does this work with local recordings?**
A: No, only cloud recordings accessible via Zoom's API.

**Q: Is my data secure?**
A: The tool only stores files locally on your computer. Nothing is sent anywhere except to Zoom's official API.

**Q: Can I use this on multiple computers?**
A: Yes, but you'll need to set up the `.env` file on each computer. The authorization works independently on each machine.

---

**Ready to get started? Follow the Quick Start Guide above!** 🚀
