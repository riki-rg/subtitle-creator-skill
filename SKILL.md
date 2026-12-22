---
name: subtitle-creator
description: Use for timed subtitle transcription, translation, and QA.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [subtitle, srt, whisper, transcription, translation, timing]
    related_skills: [whisper]
---

# Subtitle Creator

## Overview

Create subtitles from the actual audio, not by translating a possibly misaligned subtitle file. Keep the original audio timeline, preserve dialogue turns, and separate speech recognition from translation and timing QA. Whisper timestamps are alignment estimates, not proof that every line is present or perfectly synchronized.

## When to Use

- Transcribe films or long videos in one or more spoken languages.
- Translate timed transcripts into Indonesian or another target language.
- Diagnose missing dialogue, drift, badly segmented cues, or malformed SRT.

Do not claim perfect coverage from ASR alone. Use media the user provides or has rights to process; do not fetch copyrighted films from unofficial sources.

## Workflow

1. **Inspect timeline.** Use `ffprobe` to confirm duration, audio streams, and stream start-time offset. Keep the source unchanged. Extract a dialogue track with `ffmpeg` only when needed. Do not trim silence or reset timestamps without recording the offset.
2. **Transcribe original speech.** Use multilingual Whisper/faster-whisper; auto-detect language or specify it per known section. Request segment timestamps; request word timestamps when available and practical. Whisper `translate` outputs English, not Indonesian. Avoid VAD by default when completeness matters; if used, compare against the full audio because quiet speech may be discarded.
3. **Handle long films.** Use a full-timeline implementation when supported. If chunking, include overlap, preserve absolute start offsets, deduplicate overlap, then sort and verify cues. Never leave chunk-relative times in the final SRT. Save per-chunk checkpoints.
4. **Review recognition before translation.** Listen to uncertain spans, overlapping speech, names, music/noise, and language switches. Mark unintelligible speech honestly. ASR can hallucinate speech over silence/music and omit dialogue; check around gaps and scene transitions.
5. **Translate cue text, not timing.** Batch cue text while preserving IDs, timestamps, order, and speaker labels. Use concise, natural Indonesian, consistent terminology, and character voice. Don't merge, split, reorder, or retime cues unless a timing edit is justified. Avoid overlong reading speed.
6. **Align and audit coverage.** For timing issues, use word-level timestamps or a suitable forced aligner such as WhisperX; alignment cannot recover words ASR omitted. Compare SRT with audio from beginning, middle, end, scene cuts, quiet spans, overlaps, and music. Review in a player against the actual film.
7. **Validate.** Run `python3 scripts/check_srt.py file.srt`. Fix structural errors and review warnings (overlap, long cues/lines, high reading speed). Thresholds are aids, not universal law. Ensure UTF-8, increasing starts, positive durations, and a final cue.
8. **Disclose scope.** Report source track/language assumptions, target language, model, whether word alignment and full playback review were done, and uncertain spans. Never claim fully synced unless checked in playback.

## Token and Compute Discipline

- Local Whisper/faster-whisper inference uses local CPU/GPU, not hosted LLM tokens; model weights may need a one-time download. Verify tool/runtime availability.
- Cloud ASR may charge by audio duration or provider units. Check current pricing before estimating.
- LLM translation consumes tokens for transcript text and prompts, not raw video when only text is sent. Translate in cue batches, keep prompts short, and don't resend the whole transcript. Never drop cues just to save tokens.
- State cost drivers, not invented totals, unless provider and actual usage are known.

## Common Pitfalls

1. Segment timestamps are estimates; default Whisper is not guaranteed word-sync.
2. Translation cannot recover speech the ASR omitted. Audit source audio for coverage.
3. Chunk-relative times cause drift; add each absolute offset once and deduplicate overlap.
4. VAD, silence trimming, and stream offsets can omit speech or shift timing.
5. Never invent dialogue for unclear speech; flag for listening.

## Verification Checklist

- [ ] Correct audio stream and timeline offset confirmed.
- [ ] Original-language timestamped transcript retained.
- [ ] Chunk offsets and overlaps handled if chunked.
- [ ] Translation preserves cue sequence and timestamps.
- [ ] SRT checker passes and warnings reviewed.
- [ ] Playback checked at start, middle, end, scene cuts, and flagged spans.
- [ ] Uncertain or unreviewed sections disclosed.

## SRT Checker

```bash
python3 scripts/check_srt.py output.srt
python3 scripts/check_srt.py --self-test
```

Structural errors exit 1; warnings requiring review exit 2; clean checks exit 0.