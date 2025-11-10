#!/usr/bin/env python3
"""
Zoom Transcript Extractor - Main Script

Downloads Zoom Cloud Recording transcripts and converts them to markdown format.
Checks for existing recordings to avoid duplicates.
"""

import os
import sys
from pathlib import Path
from config import Config
from zoom_api import ZoomAPIClient
from transcript_converter import TranscriptConverter


def get_destination_directory(default_dir: str = "") -> Path:
    """
    Prompt user for destination directory and validate it.
    
    Args:
        default_dir: Default directory path from config
    
    Returns:
        Path object for the destination directory
    """
    print("\n" + "="*60)
    print("Zoom Transcript Extractor")
    print("="*60)
    
    # If default directory is set, use it
    if default_dir:
        default_path = Path(default_dir).expanduser().resolve()
        print(f"\nUsing default output directory: {default_path}")
        
        # Create if it doesn't exist
        if not default_path.exists():
            try:
                default_path.mkdir(parents=True, exist_ok=True)
                print(f"Created directory: {default_path}")
            except Exception as e:
                print(f"Warning: Could not create default directory: {str(e)}")
                print("Falling back to manual entry...")
                default_dir = ""  # Fall through to manual entry
        
        if default_dir:  # If still set, return it
            return default_path
    
    print("\nWhere would you like to save the transcript files?")
    print("(Enter the full path to the destination directory)")
    if default_dir == "":
        print("(Tip: Set DEFAULT_OUTPUT_DIR in .env to skip this prompt)")
    
    while True:
        user_input = input("\nDestination path: ").strip()
        
        if not user_input:
            print("Error: Please provide a valid directory path.")
            continue
        
        # Expand user home directory if ~ is used
        dest_path = Path(user_input).expanduser().resolve()
        
        # Check if path exists
        if dest_path.exists():
            if not dest_path.is_dir():
                print(f"Error: '{dest_path}' exists but is not a directory.")
                continue
            
            # Ask for confirmation
            print(f"\nUsing existing directory: {dest_path}")
            confirm = input("Continue? (y/n): ").strip().lower()
            if confirm in ['y', 'yes']:
                return dest_path
        else:
            # Ask to create directory
            print(f"\nDirectory does not exist: {dest_path}")
            create = input("Create it? (y/n): ").strip().lower()
            if create in ['y', 'yes']:
                try:
                    dest_path.mkdir(parents=True, exist_ok=True)
                    print(f"Created directory: {dest_path}")
                    return dest_path
                except Exception as e:
                    print(f"Error creating directory: {str(e)}")
                    continue


def setup_output_directories(base_path: Path) -> tuple:
    """
    Create markdown and vtt subdirectories.
    
    Args:
        base_path: Base destination path
    
    Returns:
        Tuple of (markdown_path, vtt_path)
    """
    markdown_path = base_path / "markdown"
    vtt_path = base_path / "vtt"
    
    # Create directories if they don't exist
    markdown_path.mkdir(exist_ok=True)
    vtt_path.mkdir(exist_ok=True)
    
    print(f"\nOutput directories:")
    print(f"  Markdown files: {markdown_path}")
    print(f"  VTT files: {vtt_path}")
    
    return markdown_path, vtt_path


def get_existing_recordings(markdown_path: Path) -> set:
    """
    Extract recording metadata from existing markdown files.
    
    Args:
        markdown_path: Path to markdown directory
    
    Returns:
        Set of tuples (topic, date, duration) for existing recordings
    """
    existing_recordings = set()
    
    try:
        for md_file in markdown_path.glob("*.md"):
            # Read file and extract metadata
            try:
                with open(md_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                    import re
                    # Extract topic (first heading)
                    topic_match = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
                    topic = topic_match.group(1).strip() if topic_match else None
                    
                    # Extract date
                    date_match = re.search(r'\*\*Date:\*\*\s+(.+)', content)
                    date = date_match.group(1).strip() if date_match else None
                    
                    # Extract duration
                    duration_match = re.search(r'\*\*Duration:\*\*\s+(.+)', content)
                    duration = duration_match.group(1).strip() if duration_match else None
                    
                    if topic and date and duration:
                        # Create a unique identifier tuple
                        existing_recordings.add((topic, date, duration))
            except Exception as e:
                print(f"Warning: Could not read {md_file}: {str(e)}")
    
    except Exception as e:
        print(f"Warning: Error scanning existing files: {str(e)}")
    
    return existing_recordings


def process_recordings(client: ZoomAPIClient, recordings: list, 
                       existing_recordings: set, markdown_path: Path, 
                       vtt_path: Path) -> int:
    """
    Process and download new recordings.
    
    Args:
        client: ZoomAPIClient instance
        recordings: List of recording objects
        existing_recordings: Set of tuples (topic, date, duration) for existing recordings
        markdown_path: Path to save markdown files
        vtt_path: Path to save VTT files
    
    Returns:
        Number of new transcripts downloaded
    """
    new_count = 0
    
    for meeting in recordings:
        # Extract metadata
        metadata = client.extract_meeting_metadata(meeting)
        
        # Create identifier for this recording
        topic = metadata['topic']
        start_time = metadata['start_time']
        duration = metadata['duration']
        
        # Format duration to match what's in the markdown file
        from transcript_converter import TranscriptConverter
        duration_str = TranscriptConverter.format_duration(duration)
        
        # Create comparison tuple
        recording_signature = (topic, start_time, duration_str)
        
        # Skip if already downloaded (compare by topic, date, and duration)
        if recording_signature in existing_recordings:
            print(f"\nSkipping '{topic}' - already downloaded")
            continue
        
        # Find transcript files
        transcript_files = client.find_transcript_files(meeting)
        
        if not transcript_files:
            print(f"\nSkipping '{metadata['topic']}' - no transcript available")
            continue
        
        print(f"\nProcessing: {metadata['topic']}")
        print(f"  Date: {metadata['start_time']}")
        print(f"  Duration: {metadata['duration']} minutes")
        
        # Download first transcript file
        transcript = transcript_files[0]
        download_url = transcript['download_url']
        
        # Create filename
        base_filename = TranscriptConverter.create_filename_from_metadata(metadata)
        vtt_filename = f"{base_filename}.vtt"
        md_filename = f"{base_filename}.md"
        
        vtt_output_path = vtt_path / vtt_filename
        md_output_path = markdown_path / md_filename
        
        # Download VTT file
        print(f"  Downloading transcript...")
        if client.download_transcript(download_url, str(vtt_output_path)):
            print(f"  ✓ Saved VTT: {vtt_filename}")
            
            # Convert to markdown
            try:
                markdown_content = TranscriptConverter.generate_markdown(
                    str(vtt_output_path), 
                    metadata
                )
                
                with open(md_output_path, 'w', encoding='utf-8') as f:
                    f.write(markdown_content)
                
                print(f"  ✓ Saved Markdown: {md_filename}")
                new_count += 1
            
            except Exception as e:
                print(f"  ✗ Error converting to markdown: {str(e)}")
        else:
            print(f"  ✗ Failed to download transcript")
    
    return new_count


def main():
    """Main execution function."""
    try:
        # Load configuration
        print("\nLoading configuration...")
        config = Config()
        credentials = config.get_credentials()
        
        # Get destination directory (use default if set)
        dest_path = get_destination_directory(credentials.get('default_output_dir', ''))
        
        # Setup output directories
        markdown_path, vtt_path = setup_output_directories(dest_path)
        
        # Get existing recordings by comparing topic, date, and duration
        print("\nScanning for existing transcripts...")
        existing_recordings = get_existing_recordings(markdown_path)
        print(f"Found {len(existing_recordings)} existing recording(s)")
        
        # Initialize Zoom API client
        print("\nConnecting to Zoom API...")
        client = ZoomAPIClient(
            credentials['client_id'],
            credentials['client_secret'],
            credentials['redirect_uri']
        )
        
        # Fetch cloud recordings
        print("\nFetching cloud recordings from your account...")
        recordings = client.get_cloud_recordings()
        print(f"Found {len(recordings)} total recording(s) in Zoom")
        
        if not recordings:
            print("\nNo recordings found in your Zoom account.")
            print("Make sure you have cloud recordings available.")
            return
        
        # Filter and process new recordings
        print("\nProcessing recordings...")
        print("-" * 60)
        
        new_count = process_recordings(
            client, 
            recordings, 
            existing_recordings, 
            markdown_path, 
            vtt_path
        )
        
        # Summary
        print("\n" + "=" * 60)
        print("Summary")
        print("=" * 60)
        print(f"Total recordings in Zoom: {len(recordings)}")
        print(f"Already downloaded: {len(existing_recordings)}")
        print(f"Newly downloaded: {new_count}")
        print(f"\nFiles saved to:")
        print(f"  {dest_path}")
        print("=" * 60 + "\n")
    
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user.")
        sys.exit(0)
    
    except Exception as e:
        print(f"\nError: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()

