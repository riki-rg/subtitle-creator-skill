# Subtitle Creator for Hermes Agent

A practical Hermes skill for turning a lawful audio/video source into multilingual subtitles, translating cue text without shifting timestamps, and auditing SRT structure and readability. It includes Indonesian translation notes, a run manifest template, and a standard-library-only SRT checker. A clean lint result does **not** establish that speech is complete or synchronized; verify against the actual audio.

## Status and requirements

- The workflow and SRT checker are ready to use locally. `python3 scripts/check_srt.py --self-test` verifies the checker.
- The skill documents Whisper/faster-whisper and optional WhisperX; it does not install either tool. Install and test the ASR model separately in an isolated environment.
- Requires Python 3 for the checker and `ffmpeg`/`ffprobe` to inspect/extract audio. ASR has additional dependencies and downloads model weights on first use.
- Local ASR inference uses CPU/GPU, not hosted LLM tokens. Sending transcript text to a hosted translator uses tokens.

## Install the skill

Copy `SKILL.md` and the repository's `scripts/` and `references/` folders into:

```text
$HERMES_HOME/skills/media/subtitle-creator/
```

Restart the Hermes session or run `/reset` to load a newly installed skill.

## One short end-to-end path

1. Inspect streams and duration: `ffprobe -v error -show_format -show_streams -of json input.mkv`. Select the dialogue track and note its `start_time`.
2. Test a 3–5 minute excerpt with multilingual Whisper. Keep the original-language JSON and request word timestamps. The CLI example in `SKILL.md` is for reference; it has not been run by this repo's test suite.
3. Check audio coverage and timing in playback, then process the full timeline. If chunking, record absolute offsets, overlap, and checkpoints.
4. Translate cue text in batches without changing IDs/timestamps. Follow `references/indonesian-style.md`.
5. Run `python3 scripts/check_srt.py --self-test` and `python3 scripts/check_srt.py output.srt`; review every warning.
6. Play the SRT with the actual video and check the beginning, middle, end, scene cuts and chunk boundaries. Record what was not reviewed in `references/run-manifest-template.md`.

See `SKILL.md` for the full workflow, timing caveats, and citations.
