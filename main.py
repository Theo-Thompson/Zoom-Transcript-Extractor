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


def get_destination_directory() -> Path:
    """
    Prompt user for destination directory and validate it.
    
    Returns:
        Path object for the destination directory
    """
    print("\n" + "="*60)
    print("Zoom Transcript Extractor")
    print("="*60)
    print("\nWhere would you like to save the transcript files?")
    print("(Enter the full path to the destination directory)")
    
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


def get_existing_recording_ids(markdown_path: Path) -> set:
    """
    Extract recording IDs from existing markdown files.
    
    Args:
        markdown_path: Path to markdown directory
    
    Returns:
        Set of recording IDs that have been downloaded
    """
    existing_ids = set()
    
    try:
        for md_file in markdown_path.glob("*.md"):
            # Read file and look for Recording ID
            try:
                with open(md_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    # Look for "**Recording ID:** <id>"
                    import re
                    match = re.search(r'\*\*Recording ID:\*\*\s+(.+)', content)
                    if match:
                        recording_id = match.group(1).strip()
                        existing_ids.add(recording_id)
            except Exception as e:
                print(f"Warning: Could not read {md_file}: {str(e)}")
    
    except Exception as e:
        print(f"Warning: Error scanning existing files: {str(e)}")
    
    return existing_ids


def process_recordings(client: ZoomAPIClient, recordings: list, 
                       existing_ids: set, markdown_path: Path, 
                       vtt_path: Path) -> int:
    """
    Process and download new recordings.
    
    Args:
        client: ZoomAPIClient instance
        recordings: List of recording objects
        existing_ids: Set of already downloaded recording IDs
        markdown_path: Path to save markdown files
        vtt_path: Path to save VTT files
    
    Returns:
        Number of new transcripts downloaded
    """
    new_count = 0
    
    for meeting in recordings:
        # Extract metadata
        metadata = client.extract_meeting_metadata(meeting)
        recording_id = metadata['recording_id']
        
        # Skip if already downloaded
        if recording_id in existing_ids:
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
        
        # Get destination directory from user
        dest_path = get_destination_directory()
        
        # Setup output directories
        markdown_path, vtt_path = setup_output_directories(dest_path)
        
        # Get existing recording IDs
        print("\nScanning for existing transcripts...")
        existing_ids = get_existing_recording_ids(markdown_path)
        print(f"Found {len(existing_ids)} existing recording(s)")
        
        # Initialize Zoom API client
        print("\nConnecting to Zoom API...")
        client = ZoomAPIClient(
            credentials['account_id'],
            credentials['client_id'],
            credentials['client_secret']
        )
        
        # Fetch cloud recordings
        print("Fetching cloud recordings...")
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
            existing_ids, 
            markdown_path, 
            vtt_path
        )
        
        # Summary
        print("\n" + "=" * 60)
        print("Summary")
        print("=" * 60)
        print(f"Total recordings in Zoom: {len(recordings)}")
        print(f"Already downloaded: {len(existing_ids)}")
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

