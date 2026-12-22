# Subtitle Creator for Hermes Agent

A practical Hermes skill for transcribing lawful audio/video, translating cue text while preserving timestamps, and auditing SRT structure/readability. It includes Indonesian translation notes, a run manifest template, and a standard-library-only SRT checker.

## Readiness

- The documented workflow and SRT checker are ready. The checker self-test and Python compilation pass.
- This does not mean the speech-recognition pipeline is installed here: OpenAI Whisper, faster-whisper, and WhisperX are not present in the current environment. Install an ASR tool separately in a compatible isolated environment before processing media.
- Requires Python 3 for the checker and `ffmpeg`/`ffprobe` for inspection/extraction. ASR adds dependencies and may download large model weights.
- A clean SRT lint result does not prove dialogue coverage or audio synchronization; listen/watch the actual media.
- Local ASR inference uses CPU/GPU, not hosted LLM tokens. Sending transcript text to a hosted translator uses tokens.

## Install the skill

Copy `SKILL.md`, `scripts/`, and `references/` into:

```text
$HERMES_HOME/skills/media/subtitle-creator/
```

Restart the Hermes session or run `/reset` to load a newly installed skill.

## Short path

1. Inspect streams and duration: `ffprobe -v error -show_format -show_streams -of json input.mkv`. Select the dialogue stream and record its `start_time`.
2. Test representative 3–5 minute excerpts with multilingual Whisper. Keep original-language JSON and request word timestamps. See `SKILL.md` for a sample command; it has not been run by this repository's test suite.
3. Verify coverage and timing in playback, then process the full timeline. If chunking, record absolute offsets, overlap, and checkpoints.
4. Translate cue text in batches without changing IDs/timestamps. Follow `references/indonesian-style.md`.
5. Run `python3 scripts/check_srt.py --self-test` and `python3 scripts/check_srt.py output.srt`; review every warning.
6. Play the SRT with the actual video and check the beginning, middle, end, scene cuts, and chunk boundaries. Record what was not reviewed in `references/run-manifest-template.md`.

See `SKILL.md` for the full workflow, references, and timing caveats.
