---
name: subtitle-creator
description: Use for multilingual timed subtitle transcription, translation, and QA.
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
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

**Readiness gate:** Distinguish the documented skill/checker from the actual ASR pipeline. Before claiming the workflow is ready for a film, verify the chosen ASR CLI/package, compatible runtime, model availability, and one successful short-clip transcription; a passing SRT checker proves none of those.

1. **Inspect timeline.** Use `ffprobe` to confirm duration, audio streams, and stream start-time offset. Keep the source unchanged. Extract a dialogue track with `ffmpeg` only when needed. Do not trim silence or reset timestamps without recording the offset.
2. **Transcribe original speech.** Use multilingual Whisper/faster-whisper; auto-detect language or specify it per known section. Request segment timestamps; request word timestamps when available and practical. Whisper `translate` outputs English, not Indonesian. Avoid VAD by default when completeness matters; if used, compare against the full audio because quiet speech may be discarded.
3. **Handle long films.** Use a full-timeline implementation when supported. If chunking, include overlap, preserve absolute start offsets, deduplicate overlap, then sort and verify cues. Never leave chunk-relative times in the final SRT. Save per-chunk checkpoints.
4. **Review recognition before translation.** Listen to uncertain spans, overlapping speech, names, music/noise, and language switches. Mark unintelligible speech honestly. ASR can hallucinate speech over silence/music and omit dialogue; check around gaps and scene transitions.
5. **Translate cue text, not timing.** Batch cue text while preserving IDs, timestamps, order, and speaker labels. Use natural language for each requested target, consistent terminology, and character voice. Don't merge, split, reorder, or retime cues unless a timing edit is justified. Avoid overlong reading speed.
6. **Align and audit coverage.** For timing issues, use word-level timestamps or a suitable forced aligner such as WhisperX; alignment cannot recover words ASR omitted. Compare SRT with audio from beginning, middle, end, scene cuts, quiet spans, overlaps, and music. Review in a player against the actual film.
7. **Validate.** Run `python3 scripts/check_srt.py file.srt`. Defaults reflect an Indonesian-subtitle starting point: 42 characters/line, 17 characters/second, 0.833–7 seconds per cue, max 2 lines. Review warnings (overlap, cue duration, long lines, high reading speed); override thresholds for the target platform/language. Ensure UTF-8, increasing starts, positive durations, and a final cue.
8. **Disclose scope.** Report source track/language assumptions, target language, model, whether word alignment and full playback review were done, and uncertain spans. Never claim fully synced unless checked in playback.

## Interactive Multi-Language Mode

For a reliable model-agnostic translation process and reusable cue-batch prompt, follow `references/translation-workflow.md`.

Treat language selection as part of the conversation, not a fixed Indonesian-only setting. If the user's request does not identify the source and target language(s), ask only for the missing choices before starting. For a vague request such as “make subtitles for this film,” ask in one concise turn:

1. Transcribe the film's audio, or translate an existing subtitle file?
2. Spoken language(s), or auto-detect if unknown? Mention code-switching may need correction.
3. Output language(s)? Accept one or several; ask locale/script only when it matters (for example `pt-BR` vs `pt-PT`, or Simplified vs Traditional Chinese).
4. Any preferred register or platform style? Otherwise use natural, audience-appropriate language.

Example: “I can transcribe the audio or translate an SRT. Which source language (or should I detect it), and which output language(s)? You can name several, such as French and Japanese.”

Separate ASR capability from translation capability: the speech model must support the source language; the translation model/tool must support each target. Whisper's `--task translate` outputs English only; for other targets, translate the transcript text with an available LLM/translation tool. Check each capability instead of promising universal language coverage. If a requested language is unsupported, explain the limitation and offer an alternative before processing.

For each requested target, create a separate subtitle file from the original-language transcript. Never translate one target-language version into another. Preserve cue IDs, order, and timestamps; translate only cue text unless an explicitly justified timing edit is needed. Use a glossary to keep names, honorifics, recurring terms, and character voice consistent. Keep native characters/diacritics. For right-to-left languages, preserve the text and check rendering in the intended player; do not insert invisible direction marks blindly. Use `film.<BCP-47-tag>.srt` filenames when useful (for example `film.id-ID.srt`, `film.pt-BR.srt`, `film.zh-Hans.srt`).

Apply `references/indonesian-style.md` only when Indonesian is a target. For other languages, follow the requested platform guide when available; do not assume Indonesian line-length, reading-speed, punctuation, or line-breaking rules are universal. The checker accepts explicit `--max-cps`, `--max-line`, `--min-duration`, and `--max-duration` values. State which thresholds were used, or treat its Indonesian-oriented defaults as warnings to review rather than universal requirements. Validate every target file separately, then playback-check each language for meaning, script rendering, and sync.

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

## Quick Tutorial

1. Follow `references/setup.md` to install the isolated ASR runtime on Linux, macOS, or Windows. Verify `ffmpeg`, `ffprobe`, the CLI version, and a short `tiny`-model smoke test before processing a full film. Linux x86-64 with Python 3.13 and 3.14 on CPU `int8` was exercised; macOS and Windows steps are documented but not independently tested. Check compatible wheels for other OS/architecture combinations. Never install into Hermes's Python; keep model weights out of the film folder.
2. Inspect the input without changing it:

```bash
ffprobe -v error -show_format -show_streams -of json input.mkv
```

Choose the dialogue audio stream, not commentary or a descriptive audio track. Record container duration and stream `start_time`. When you need to extract a specific stream, use its global stream index from `ffprobe` (replace `2` with that index): `ffmpeg -i input.mkv -map 0:2 -vn -ac 1 -ar 16000 work/dialogue.wav`. Keep the source unchanged. Record any non-zero stream offset and compare extracted audio start/end with the video timeline before using chunk offsets.
3. Test representative 3–5 minute excerpts at the beginning, middle, end, plus any multilingual/noisy scene. Use a multilingual model, not an English-only `.en` model; set `--language` for known monolingual excerpts, or omit it for detection. Example with the installed faster-whisper CLI: `whisper-ctranslate2 work/dialogue.wav --model small --device cpu --compute_type int8 --word_timestamps True --output_format all --output_dir work/asr` (add `--language English` when appropriate). Use `--model tiny` for a quick smoke test and a stronger multilingual model such as `small` or `medium` for production after a quality spot-check. JSON retains segment and word timestamps; timestamps are estimates, not a sync guarantee. SRT stays phrase/cue based. Whisper's built-in translation is for English, so translate cue text separately for Indonesian. The installed CLI and tiny-model path were exercised successfully on a short public English speech sample; this is an ASR smoke test, not a quality or Indonesian-accuracy benchmark.
4. Check the excerpt by listening to it with the source video. Fix language, audio-track selection, names, and missed dialogue before processing the full film. If using WhisperX alignment, first check that a compatible alignment model supports the source language. Review failures manually; alignment cannot fix a wrong transcript and overlap is difficult for ASR/alignment.
5. For a 3-hour source, prefer full-timeline processing if the selected tool reliably handles it. If splitting into chunks, note every absolute offset and use overlap. Preserve checkpoints and a manifest; deduplicate overlap, then verify the first and last cue of each chunk and listen across chunk boundaries. Do not concatenate chunk SRTs without converting relative timestamps to source-timeline timestamps.
6. Translate every target directly from the original-language transcript in batches while keeping cue IDs and timestamps fixed. Apply `references/indonesian-style.md` only to Indonesian outputs; use a consistent glossary and the target platform's style for other languages.
7. Run the checker below on every target SRT. Resolve warnings with language-appropriate thresholds, then open each SRT with the actual video in VLC/mpv and spot-check the opening, end, middle, scene cuts, overlaps, quiet speech, language switches, and every chunk boundary. A checker cannot detect absent dialogue, translation errors, or prove sync.
8. Keep original ASR JSON and final SRT together with a small note stating audio stream, spoken languages, model/options, chunk offsets, uncertain spans, and what playback review was actually done. Start from `references/run-manifest-template.md`. Do not claim a full manual review unless it happened.

## SRT Checker

Defaults are a practical Indonesian-subtitle starting point based on Netflix's Indonesian guide (42 characters/line, 17 characters/second) and general requirements (two lines, 5/6-second minimum, 7-second maximum). They are not a universal law. Configure other targets explicitly.

```bash
python3 scripts/check_srt.py --self-test
python3 scripts/check_srt.py output.srt
python3 scripts/check_srt.py output.srt --max-cps 20 --max-line 42
```

Structural errors exit 1; warnings requiring review exit 2; clean checks exit 0. The checker is a lint gate, not an audio synchronization or dialogue-coverage proof.

## References

- `references/indonesian-style.md` — translated subtitle conventions and measurable defaults.
- OpenAI Whisper, model behavior, language and word timestamps: https://github.com/openai/whisper
- Cross-platform runtime setup: `references/setup.md`
- Interactive multilingual translation and cue-batch prompt: `references/translation-workflow.md`
- WhisperX, word alignment and language limitations: https://github.com/m-bain/whisperX
- Netflix Indonesian Timed Text Style Guide: https://partnerhelp.netflixstudios.com/hc/en-us/articles/216009727-Indonesian-Timed-Text-Style-Guide
- Netflix timing guidelines: https://partnerhelp.netflixstudios.com/hc/en-us/articles/360051554394-Timed-Text-Style-Guide-Subtitle-Timing-Guidelines
- FFprobe documentation: https://ffmpeg.org/ffprobe.html

These production references inform the style guide; they do not mean a personal SRT must follow Netflix delivery specs.