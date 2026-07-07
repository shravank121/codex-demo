---
name: youtube-transcript
description: Generate, fetch, save, or summarize transcripts for YouTube videos from a given YouTube URL or video ID. Use when the user asks for a YouTube transcript, captions, subtitles, spoken text, timestamped transcript, transcript file, or transcript-based summary/notes from a YouTube link.
---

# YouTube Transcript

## Overview

Use this skill to retrieve available YouTube captions/transcripts from a URL or video ID, then return, save, or process the transcript according to the user request.

## Workflow

1. Extract the YouTube video ID from the supplied URL or ID.
2. Run `scripts/fetch_youtube_transcript.py` with the URL/ID and desired output mode.
3. If the script returns a transcript, provide the transcript or save it as requested.
4. If captions are unavailable, explain that no transcript was found and suggest alternatives such as asking the user for a different video, a downloaded caption file, or permission to use another transcription method if audio processing is available.

## Script Usage

Use the bundled script first:

```bash
python3 path/to/youtube-transcript/scripts/fetch_youtube_transcript.py "https://www.youtube.com/watch?v=VIDEO_ID"
```

Useful options:

```bash
# Save plain text transcript
python3 scripts/fetch_youtube_transcript.py "URL_OR_ID" --output transcript.txt

# Save timestamped transcript
python3 scripts/fetch_youtube_transcript.py "URL_OR_ID" --format timestamped --output transcript.txt

# Save JSON segments with start/duration/text
python3 scripts/fetch_youtube_transcript.py "URL_OR_ID" --format json --output transcript.json

# Prefer specific languages before falling back to English
python3 scripts/fetch_youtube_transcript.py "URL_OR_ID" --languages en en-US hi
```

## Output Guidance

- Preserve timestamps when the user asks for timestamped transcript, captions, subtitles, or a study/review workflow where navigation matters.
- Use plain text when the user simply asks for "the transcript".
- For long transcripts, save the transcript to a file and provide a short preview plus the file path.
- Do not claim a transcript is complete unless the script successfully retrieved captions for the video.
- If YouTube blocks access, dependencies are missing, or captions are disabled, report the exact failure and the next practical option.

## Dependencies

The script uses `youtube-transcript-api`. If it is missing, install only when needed:

```bash
python3 -m pip install youtube-transcript-api
```

Network access is required to fetch public YouTube transcript data.
