# Run HARRY locally on Windows

These commands are for the HARRY repository root, not the parent folder.

## 1. Get the migrated HARRY branch

When the migration pull request has been merged into `main`, update your existing checkout:

```powershell
git switch main
git pull origin main
```

If you are testing the migration before it is merged:

```powershell
git fetch origin
git switch integration/assistant-from-ai-assitanyt-dev
```

## 2. Create and activate a Python environment

Python 3.10.11 is supported by the imported source baseline.

```powershell
py -3.10 -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
```

## 3. Install the local runtime dependencies

```powershell
python -m pip install -r requirements-local.txt
```

For the full optional speech stack (Vosk, TTS, wake-word detection and speaker verification), review `requirements.txt` before installing it. PyTorch and speaker-verification packages are large; they are not needed for the initial text/dashboard launch.

## 4. Create local configuration

```powershell
if (!(Test-Path config.json)) { Copy-Item config.example.json config.json }
```

`config.json` is ignored by Git. Keep API keys in environment variables, not in this file or the repository.

## 5. Run diagnostics, then start HARRY

```powershell
python main.py --check
python main.py
```

Open `http://127.0.0.1:8765` in your browser. The terminal also provides a text-chat prompt. Press Ctrl+C or enter `exit` to stop the console session.

Other modes:

```powershell
python main.py --text
python main.py --ui
python main.py --voice
```

Voice mode needs the optional audio packages, a compatible Vosk speech model installed locally, and any configured wake-word provider key. The Vosk model, custom `.ppn` wake-word model, speaker profile and voice recordings are intentionally not stored in Git.

## 6. Local model

The example configuration uses Ollama at `http://localhost:11434`. Start Ollama and pull the model names configured in `config.json` if local LLM responses are required. If Ollama is unavailable, HARRY should report that the provider is unavailable rather than claiming an LLM response was generated.

## 7. Desktop automation

Desktop automation runs on the Windows machine where HARRY is running. Install the optional dependencies in `requirements-local.txt`, keep the app on the local PC, and approve controlled/sensitive actions when HARRY requests confirmation. A GitHub repository or hosted web page alone cannot operate local Windows applications.

## Troubleshooting

- If `py -3.10` is not found, use `py --list` to see installed Python versions.
- If PowerShell blocks activation, use the process-scoped execution-policy command above; it does not change the machine-wide policy.
- If port 8765 is occupied, change the UI port in your ignored local `config.json`.
- Run `python main.py --check` again after dependency or configuration changes.
