#!/usr/bin/env python3
"""Fetch a transcript for a YouTube URL or video ID."""

import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse


def extract_video_id(value: str) -> str:
    value = value.strip()
    if re.fullmatch(r"[A-Za-z0-9_-]{11}", value):
        return value

    parsed = urlparse(value)
    host = parsed.netloc.lower().replace("www.", "")

    if host in {"youtube.com", "m.youtube.com", "music.youtube.com"}:
        if parsed.path == "/watch":
            video_id = parse_qs(parsed.query).get("v", [""])[0]
            if video_id:
                return video_id
        match = re.match(r"^/(shorts|embed|live)/([A-Za-z0-9_-]{11})", parsed.path)
        if match:
            return match.group(2)

    if host == "youtu.be":
        candidate = parsed.path.strip("/").split("/")[0]
        if re.fullmatch(r"[A-Za-z0-9_-]{11}", candidate):
            return candidate

    raise ValueError(f"Could not extract a YouTube video ID from: {value}")


def format_timestamp(seconds: float) -> str:
    total = int(round(seconds))
    hours, remainder = divmod(total, 3600)
    minutes, secs = divmod(remainder, 60)
    if hours:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"


def normalize_segments(transcript):
    if hasattr(transcript, "to_raw_data"):
        return transcript.to_raw_data()

    segments = []
    for segment in transcript:
        if isinstance(segment, dict):
            segments.append(segment)
            continue
        segments.append(
            {
                "text": getattr(segment, "text", ""),
                "start": getattr(segment, "start", 0),
                "duration": getattr(segment, "duration", 0),
            }
        )
    return segments


def segment_text(segment) -> str:
    return " ".join(str(segment.get("text", "")).replace("\n", " ").split())


def render_transcript(segments, output_format: str) -> str:
    segments = normalize_segments(segments)
    if output_format == "json":
        return json.dumps(segments, ensure_ascii=False, indent=2)
    if output_format == "timestamped":
        lines = []
        for segment in segments:
            text = segment_text(segment)
            if text:
                lines.append(f"[{format_timestamp(float(segment.get('start', 0)))}] {text}")
        return "\n".join(lines)
    return "\n".join(segment_text(segment) for segment in segments if segment_text(segment))


def fetch_transcript(video_id: str, languages):
    try:
        from youtube_transcript_api import YouTubeTranscriptApi
        from youtube_transcript_api._errors import NoTranscriptFound, TranscriptsDisabled
    except ImportError as exc:
        raise RuntimeError(
            "Missing dependency: youtube-transcript-api. Install it with `python3 -m pip install youtube-transcript-api`."
        ) from exc

    api = YouTubeTranscriptApi()
    if hasattr(YouTubeTranscriptApi, "get_transcript"):
        try:
            return YouTubeTranscriptApi.get_transcript(video_id, languages=languages)
        except (NoTranscriptFound, TranscriptsDisabled):
            transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)
            for transcript in transcript_list:
                try:
                    return transcript.fetch()
                except Exception:
                    continue
            raise

    try:
        return api.fetch(video_id, languages=languages)
    except (NoTranscriptFound, TranscriptsDisabled):
        transcript_list = api.list(video_id)
        for transcript in transcript_list:
            try:
                return transcript.fetch()
            except Exception:
                continue
        raise


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch a YouTube transcript from a URL or video ID.")
    parser.add_argument("url_or_id", help="YouTube URL or 11-character video ID")
    parser.add_argument("--languages", nargs="+", default=["en", "en-US"], help="Preferred transcript languages in order")
    parser.add_argument("--format", choices=["text", "timestamped", "json"], default="text", help="Output format")
    parser.add_argument("--output", help="Optional output file path")
    args = parser.parse_args()

    try:
        video_id = extract_video_id(args.url_or_id)
        segments = fetch_transcript(video_id, args.languages)
        rendered = render_transcript(segments, args.format)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    if args.output:
        Path(args.output).write_text(rendered, encoding="utf-8")
    else:
        print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
