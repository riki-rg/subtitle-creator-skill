# Subtitle Creator for Hermes Agent

A skill for generating multilingual subtitles from audio/video, translating cue text while preserving timestamps, and checking SRT structure and readability. It emphasizes dialogue coverage, absolute timeline handling for long-film chunks, and playback verification; automated checks cannot prove that speech was captured or perfectly synchronized.

## Install locally

Copy this repository's `SKILL.md` and `scripts/` directory into `$HERMES_HOME/skills/media/subtitle-creator/`. Start a new Hermes session or run `/reset` to load the new skill.

## Check an SRT

Requires Python 3; no third-party packages:

```bash
python3 scripts/check_srt.py --self-test
python3 scripts/check_srt.py movie.srt
```

Exit codes: `0` clean, `1` malformed SRT, `2` warnings to review. The checker does not evaluate audio coverage or synchronization; compare output to the source in a media player.

## Recognition and translation

Use multilingual Whisper/faster-whisper for original-language speech and timestamps. Whisper's built-in translation targets English; translate transcript cue text separately for other target languages. Local inference does not use hosted LLM tokens, though translation through a hosted LLM does. See `SKILL.md` for the full workflow and limitations.