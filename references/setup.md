# Subtitle Creator: Cross-Platform Setup

This guide installs the local ASR command used by the skill. It does not install a skill into Hermes; it only installs the transcription runtime. Commands are for a 64-bit desktop/server. Linux x86-64/Python 3.13 and 3.14/CPU `int8` were exercised on the author's machine. macOS and Windows steps are documented but not claimed tested here. Package wheels and OS package names can change; check the linked upstream docs if installation reports no compatible distribution.

## Requirements

- Python 3.11–3.14 can work where CTranslate2 publishes a compatible wheel. Linux x86-64 with Python 3.13 and 3.14, `whisper-ctranslate2 0.5.9`, `faster-whisper 1.2.1`, and CPU `int8` were installed and smoke-tested. Check wheel availability for your OS/architecture/Python; macOS and Windows instructions are documented but not independently exercised here.
- `ffmpeg` and `ffprobe` for inspecting/extracting audio. Use a trusted OS package manager or the official FFmpeg download page.
- Internet access for the first package install and model download. The selected Whisper model is cached locally afterwards.
- CPU is enough; `int8` is the portable default. GPU is optional and requires a separately compatible CTranslate2/CUDA/cuDNN stack. Do not use CUDA flags unless that stack has been installed and verified.
- Keep several GB free for packages, model cache and working audio. Larger models need more disk and RAM; exact needs vary by model and OS.

## Linux

Install Python, venv support, and FFmpeg with the distribution package manager. Debian/Ubuntu example (package versions and availability vary):

```bash
sudo apt update
sudo apt install -y python3 python3-venv ffmpeg
python3 --version
ffmpeg -version
ffprobe -version
```

Use a Python version with a CTranslate2 wheel for this OS (3.11–3.14 currently works on tested Linux x86-64; check the upstream wheel matrix for your platform). On distributions with a versioned Python, substitute that executable below. If `venv` reports that `ensurepip` is unavailable, install the matching distro venv package (for example `python3.13-venv`, or the unversioned `python3-venv` matching the default Python), then recreate the environment.

```bash
python3.13 -m venv ~/.venvs/subtitle-whisper
~/.venvs/subtitle-whisper/bin/python -m pip install --upgrade pip
~/.venvs/subtitle-whisper/bin/python -m pip install whisper-ctranslate2
~/.venvs/subtitle-whisper/bin/whisper-ctranslate2 --version
~/.venvs/subtitle-whisper/bin/whisper-ctranslate2 --help
```

Do not install packages into Hermes's Python or the system interpreter. If you do not have permission to install OS packages, use an already-installed Python with working `venv`/`pip` and an existing FFmpeg build, or ask the administrator to provide them.

## macOS

Install Homebrew if needed, then install Python and FFmpeg:

```bash
brew install python@3.13 ffmpeg
python3.13 --version
ffmpeg -version
ffprobe -version
```

Create an isolated environment and install the CLI:

```bash
python3.13 -m venv ~/.venvs/subtitle-whisper
~/.venvs/subtitle-whisper/bin/python -m pip install --upgrade pip
~/.venvs/subtitle-whisper/bin/python -m pip install whisper-ctranslate2
~/.venvs/subtitle-whisper/bin/whisper-ctranslate2 --version
```

If CTranslate2 has no compatible wheel for the Mac's CPU/OS/Python combination, try a supported Python version from 3.11–3.13 and check the upstream installation notes. Do not assume a GPU backend is available on Apple Silicon.

## Windows (PowerShell)

Install 64-bit Python 3.13 from https://www.python.org/downloads/windows/ and enable the Python launcher. Install FFmpeg from https://ffmpeg.org/download.html (choose a reputable Windows build); add its `bin` directory to PATH. Open a new PowerShell window and verify:

```powershell
py -3.13 --version
ffmpeg -version
ffprobe -version
```

Create the environment and install:

```powershell
py -3.13 -m venv "$HOME\.venvs\subtitle-whisper"
& "$HOME\.venvs\subtitle-whisper\Scripts\python.exe" -m pip install --upgrade pip
& "$HOME\.venvs\subtitle-whisper\Scripts\python.exe" -m pip install whisper-ctranslate2
& "$HOME\.venvs\subtitle-whisper\Scripts\whisper-ctranslate2.exe" --version
```

If `py -3.13` is unavailable, install a supported Python release and change the launcher version accordingly. If pip reports that no CTranslate2 distribution matches, use a Python/OS combination with an upstream wheel; do not try to repair it by installing random wheel files.

## Smoke test and first model download

Use a short audio file that you have permission to process. `tiny` is for checking the installation, not a quality recommendation. The first run downloads the model. `small` or `medium` may be more suitable for production after listening and comparing output; quality varies by source language and audio. Replace the executable below with the platform-specific path shown above.

```bash
~/.venvs/subtitle-whisper/bin/whisper-ctranslate2 excerpt.wav \
  --model tiny --device cpu --compute_type int8 \
  --word_timestamps True --output_format all --output_dir work/asr
```

On Windows PowerShell, invoke `& "$HOME\.venvs\subtitle-whisper\Scripts\whisper-ctranslate2.exe"` with the same options. Specify a known source language with `--language English` (use the actual language); omit that option for language detection. This tool's `--task translate` translates into English, not Indonesian. For Indonesian subtitles, transcribe the original speech and translate cue text separately while preserving timestamps.

Verify the result and SRT checker:

```bash
python3 /path/to/subtitle-creator/scripts/check_srt.py work/asr/excerpt.srt
```

On Windows, use `py -3.13` instead of `python3`. Find the checker inside the installed skill directory; do not assume the example path exists literally. A clean checker result does not prove dialogue coverage or synchronization; review against the source video.

## Troubleshooting

- `python: command not found`: use the platform's explicit launcher (`python3`, `python3.13`, or `py -3.13`).
- `No module named venv` / `ensurepip is not available`: install the matching OS venv package, then recreate the environment; do not reuse a half-created venv.
- `No matching distribution found for ctranslate2`: use 64-bit Python 3.11–3.14 and confirm that the OS/architecture has an upstream wheel. Linux x86-64 Python 3.13 and 3.14 were exercised here; other combinations still need their own wheel check.
- `ffmpeg` or `ffprobe` not found: install FFmpeg for the OS and reopen the terminal so PATH updates take effect.
- Model download fails: check network access to Hugging Face, disk space, and the user-writable model cache. Retry once connectivity is restored. Do not disable TLS verification.
- CUDA/cuDNN load errors: rerun with `--device cpu --compute_type int8`; GPU setup is optional.
- Out-of-memory or slow CPU: test a smaller model and a short excerpt, close other workloads, then process the full timeline only after checking quality and runtime. Do not silently skip film sections.

## Upstream references

- faster-whisper: https://github.com/SYSTRAN/faster-whisper
- whisper-ctranslate2: https://github.com/Softcatala/whisper-ctranslate2
- CTranslate2 installation and hardware support: https://opennmt.net/CTranslate2/installation.html
- FFmpeg downloads: https://ffmpeg.org/download.html
- Python downloads: https://www.python.org/downloads/