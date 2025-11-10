"""
Transcript converter for parsing VTT files and generating markdown output.
Handles transcript formatting with timestamps and speaker names.
"""

import re
import os
from datetime import datetime, timedelta
from typing import Dict, List
import webvtt


class TranscriptConverter:
    """Converter for VTT transcripts to markdown format."""
    
    @staticmethod
    def sanitize_filename(text: str) -> str:
        """
        Create a safe filename from text.
        
        Args:
            text: Original text
        
        Returns:
            Sanitized filename string
        """
        # Remove or replace invalid characters
        text = re.sub(r'[<>:"/\\|?*]', '', text)
        # Replace spaces with underscores
        text = text.replace(' ', '_')
        # Limit length
        text = text[:100]
        return text
    
    @staticmethod
    def format_duration(minutes: int) -> str:
        """
        Format duration in minutes to human-readable string.
        
        Args:
            minutes: Duration in minutes
        
        Returns:
            Formatted duration string
        """
        if minutes < 60:
            return f"{minutes} minutes"
        hours = minutes // 60
        mins = minutes % 60
        if mins == 0:
            return f"{hours} hour{'s' if hours > 1 else ''}"
        return f"{hours} hour{'s' if hours > 1 else ''} {mins} minute{'s' if mins > 1 else ''}"
    
    @staticmethod
    def parse_vtt_file(vtt_path: str) -> List[Dict[str, str]]:
        """
        Parse VTT file and extract captions with timestamps.
        
        Args:
            vtt_path: Path to VTT file
        
        Returns:
            List of caption dictionaries with timestamp and text
        """
        captions = []
        
        try:
            for caption in webvtt.read(vtt_path):
                captions.append({
                    'start': caption.start,
                    'end': caption.end,
                    'text': caption.text.strip()
                })
        except Exception as e:
            print(f"Warning: Error parsing VTT file: {str(e)}")
            # Fallback to manual parsing
            captions = TranscriptConverter._manual_parse_vtt(vtt_path)
        
        return captions
    
    @staticmethod
    def _manual_parse_vtt(vtt_path: str) -> List[Dict[str, str]]:
        """
        Manually parse VTT file as fallback.
        
        Args:
            vtt_path: Path to VTT file
        
        Returns:
            List of caption dictionaries
        """
        captions = []
        
        try:
            with open(vtt_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Split by double newlines to separate captions
            blocks = content.split('\n\n')
            
            for block in blocks:
                lines = block.strip().split('\n')
                if len(lines) >= 2:
                    # Check if second line contains timestamp
                    if '-->' in lines[0]:
                        timestamp_line = lines[0]
                    elif len(lines) > 1 and '-->' in lines[1]:
                        timestamp_line = lines[1]
                        lines = lines[1:]
                    else:
                        continue
                    
                    # Parse timestamp
                    parts = timestamp_line.split('-->')
                    if len(parts) == 2:
                        start = parts[0].strip().split()[0] if ' ' in parts[0] else parts[0].strip()
                        end = parts[1].strip().split()[0] if ' ' in parts[1] else parts[1].strip()
                        text = ' '.join(lines[1:]).strip()
                        
                        if text:
                            captions.append({
                                'start': start,
                                'end': end,
                                'text': text
                            })
        
        except Exception as e:
            print(f"Error in manual VTT parsing: {str(e)}")
        
        return captions
    
    @staticmethod
    def detect_speakers(captions: List[Dict[str, str]]) -> List[Dict[str, str]]:
        """
        Detect speaker changes in captions.
        
        Args:
            captions: List of caption dictionaries
        
        Returns:
            Captions with speaker information added
        """
        # Pattern to detect speaker names (e.g., "John Smith: " or "Speaker 1: ")
        speaker_pattern = re.compile(r'^([A-Z][^:]+):\s*(.*)$')
        
        current_speaker = None
        enhanced_captions = []
        
        for caption in captions:
            text = caption['text']
            match = speaker_pattern.match(text)
            
            if match:
                current_speaker = match.group(1).strip()
                text = match.group(2).strip()
            
            enhanced_captions.append({
                'start': caption['start'],
                'end': caption['end'],
                'text': text,
                'speaker': current_speaker
            })
        
        return enhanced_captions
    
    @staticmethod
    def generate_markdown(vtt_path: str, metadata: Dict) -> str:
        """
        Generate markdown from VTT file and metadata.
        
        Args:
            vtt_path: Path to VTT file
            metadata: Dictionary with meeting metadata
        
        Returns:
            Markdown formatted string
        """
        # Parse VTT file
        captions = TranscriptConverter.parse_vtt_file(vtt_path)
        
        if not captions:
            return TranscriptConverter._generate_empty_transcript(metadata)
        
        # Detect speakers
        captions = TranscriptConverter.detect_speakers(captions)
        
        # Build markdown
        md_lines = []
        
        # Title
        topic = metadata.get('topic', 'Untitled Meeting')
        md_lines.append(f"# {topic}\n")
        
        # Metadata section
        md_lines.append("## Meeting Information\n")
        
        # Format start time
        start_time = metadata.get('start_time', '')
        if start_time:
            try:
                dt = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
                formatted_time = dt.strftime('%B %d, %Y at %I:%M %p %Z')
                md_lines.append(f"**Date:** {formatted_time}\n")
            except:
                md_lines.append(f"**Date:** {start_time}\n")
        
        # Duration
        duration = metadata.get('duration', 0)
        if duration:
            md_lines.append(f"**Duration:** {TranscriptConverter.format_duration(duration)}\n")
        
        # Host
        host_email = metadata.get('host_email', '')
        if host_email:
            md_lines.append(f"**Host:** {host_email}\n")
        
        # Participants
        participants = metadata.get('participants', [])
        if participants:
            md_lines.append(f"**Participants:** {', '.join(participants)}\n")
        
        # Recording IDs
        md_lines.append(f"**Recording ID:** {metadata.get('recording_id', 'unknown')}\n")
        md_lines.append(f"**Meeting ID:** {metadata.get('meeting_id', 'unknown')}\n")
        
        # Transcript section
        md_lines.append("\n---\n")
        md_lines.append("## Transcript\n")
        
        # Group captions by speaker and timestamp
        previous_speaker = None
        previous_timestamp = None
        
        for caption in captions:
            timestamp = caption['start']
            speaker = caption.get('speaker')
            text = caption['text']
            
            if not text:
                continue
            
            # Add timestamp if it's different from previous
            if timestamp != previous_timestamp:
                md_lines.append(f"\n**[{timestamp}]**\n")
                previous_timestamp = timestamp
            
            # Add speaker if it changed
            if speaker and speaker != previous_speaker:
                md_lines.append(f"\n**{speaker}:**\n")
                previous_speaker = speaker
            elif not speaker and previous_speaker:
                # Speaker ended, reset
                previous_speaker = None
            
            md_lines.append(f"{text}\n")
        
        return ''.join(md_lines)
    
    @staticmethod
    def _generate_empty_transcript(metadata: Dict) -> str:
        """
        Generate markdown for meetings without transcripts.
        
        Args:
            metadata: Dictionary with meeting metadata
        
        Returns:
            Markdown formatted string
        """
        md_lines = []
        
        topic = metadata.get('topic', 'Untitled Meeting')
        md_lines.append(f"# {topic}\n\n")
        md_lines.append("## Meeting Information\n\n")
        
        start_time = metadata.get('start_time', '')
        if start_time:
            md_lines.append(f"**Date:** {start_time}\n")
        
        md_lines.append(f"**Recording ID:** {metadata.get('recording_id', 'unknown')}\n\n")
        md_lines.append("---\n\n")
        md_lines.append("## Transcript\n\n")
        md_lines.append("*No transcript available for this recording.*\n")
        
        return ''.join(md_lines)
    
    @staticmethod
    def create_filename_from_metadata(metadata: Dict) -> str:
        """
        Create a filename from meeting metadata.
        
        Args:
            metadata: Dictionary with meeting metadata
        
        Returns:
            Sanitized filename without extension
        """
        topic = metadata.get('topic', 'untitled')
        start_time = metadata.get('start_time', '')
        
        # Parse date from start_time
        date_str = ''
        if start_time:
            try:
                dt = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
                date_str = dt.strftime('%Y-%m-%d')
            except:
                pass
        
        # Combine topic and date
        if date_str:
            filename = f"{date_str}_{topic}"
        else:
            filename = topic
        
        return TranscriptConverter.sanitize_filename(filename)

