# Subtitle Creator for Hermes Agent

A practical Hermes skill for transcribing lawful audio/video, translating cue text into one or more user-selected languages while preserving timestamps, and auditing SRT structure/readability. It includes Indonesian style notes, a run manifest template, and a standard-library-only SRT checker.

## Readiness and compatibility

- The skill includes the end-to-end workflow, interactive language selection, multi-target translation guidance, platform-specific ASR installation notes, a run manifest template, Indonesian style guidance, and a standard-library-only SRT checker. See `references/translation-workflow.md` for cue-batch instructions and a reusable translation prompt.
- The ASR path uses `whisper-ctranslate2` / faster-whisper in an isolated Python environment plus FFmpeg. See `references/setup.md` for Linux, macOS, Windows, model download, smoke-test, and troubleshooting instructions.
- Linux x86-64 with Python 3.13 and 3.14, CPU `int8`, `whisper-ctranslate2 0.5.9`, `faster-whisper 1.2.1`, and CTranslate2 4.9.4 was exercised. macOS and Windows steps are documented but not independently tested here. Confirm a compatible CTranslate2 wheel exists for the target OS, architecture, and Python release before relying on it.
- Whisper model weights download on first use and require disk space/network. CPU is supported; GPU/CUDA setup is optional and hardware-specific.
- The checker self-test passes. A clean SRT lint result does not prove dialogue coverage, translation quality, or audio synchronization; listen/watch the actual media.
- Local ASR inference uses local CPU/GPU, not hosted LLM tokens. Sending transcript text to a hosted translator uses tokens.

## Install the skill in Hermes

Copy the complete skill folder (`SKILL.md`, `scripts/`, `references/`, and this README if desired) into the active Hermes home:

```text
$HERMES_HOME/skills/media/subtitle-creator/
```

If `HERMES_HOME` is unset, Hermes normally uses `~/.hermes`; with profiles or custom homes, install under the active profile's home instead. Restart the Hermes session or run `/reset` to load the skill. This only installs the instructions/checker; install the separate ASR runtime by following `references/setup.md`. The Python ASR venv and model cache are machine-local and do not need to be copied with the skill.

## Short path

1. Install Python/FFmpeg and the isolated ASR CLI using `references/setup.md`; verify the CLI and run the short `tiny`-model smoke test before processing a film.
2. Confirm whether to transcribe audio or translate an existing SRT. Ask for any missing source language and one or more target languages/locales; offer detection for unknown source language and verify translation-tool support before proceeding.
3. Inspect streams and duration: `ffprobe -v error -show_format -show_streams -of json input.mkv`. Select the dialogue stream and record its `start_time`.
4. Test representative 3–5 minute excerpts with a multilingual Whisper model. Keep original-language JSON and request word timestamps. Review coverage/timing in playback, then process the full timeline. If chunking, record absolute offsets, overlap, and checkpoints.
5. Translate each target directly from the original-language transcript; retain IDs and timestamps and save separate SRTs per locale. Apply Indonesian style notes only to Indonesian; use target-language/platform rules elsewhere. See `references/translation-workflow.md` for an interactive questionnaire and batch prompt.
6. Run the checker self-test and check every target SRT with the script in the installed skill directory, for example: `python3 "$HERMES_HOME/skills/media/subtitle-creator/scripts/check_srt.py" output.srt` (replace the path with the active skill location; on Windows use `py -3.13`). Review warnings with language-appropriate limits.
7. Play each SRT with the actual video and check the beginning, middle, end, scene cuts, and chunk boundaries. Record what was not reviewed in `references/run-manifest-template.md`.

See `SKILL.md` for the full workflow, references, and timing caveats.
