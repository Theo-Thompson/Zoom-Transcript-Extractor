# Quick Start Guide

Get up and running with Zoom Transcript Extractor in 5 minutes!

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 2: Get Zoom API Credentials

1. Visit https://marketplace.zoom.us/develop/create
2. Create a "Server-to-Server OAuth" app
3. Add these scopes:
   - `recording:read:admin`
   - `recording:read:list_recording_files:admin`
4. Activate the app
5. Copy your Account ID, Client ID, and Client Secret

## Step 3: Configure Credentials

```bash
cp env.template .env
```

Edit `.env` and add your credentials:
```
ZOOM_ACCOUNT_ID=your_actual_account_id
ZOOM_CLIENT_ID=your_actual_client_id
ZOOM_CLIENT_SECRET=your_actual_client_secret
```

## Step 4: Run the Tool

```bash
python main.py
```

Or make it executable and run directly:
```bash
chmod +x main.py
./main.py
```

## Step 5: Choose Output Directory

When prompted, enter the path where you want to save transcripts:
```
Destination path: ~/Documents/zoom-transcripts
```

The tool will:
- Create `markdown/` and `vtt/` subdirectories
- Download new transcripts from Zoom
- Convert them to markdown format
- Skip any previously downloaded recordings

## What You Get

- **VTT files**: Original transcript files in `vtt/` folder
- **Markdown files**: Formatted transcripts in `markdown/` folder with:
  - Meeting title, date, duration
  - Host and participant information
  - Full transcript with timestamps
  - Speaker detection (when available)

## Need Help?

See the full [README.md](README.md) for detailed documentation and troubleshooting.

