# HARRY — Personal AI Assistant

HARRY is a local-first personal AI assistant. Its application code and configuration can stay on a USB pendrive, while it runs on the Windows computer you connect it to. HARRY provides a local browser dashboard and a terminal chat interface.

## What is included in the current runnable baseline

The HARRY repository currently contains the assistant application baseline:

- **Text conversation:** interact with HARRY from the terminal.
- **Local dashboard:** browser interface served from your computer (default: `http://127.0.0.1:8765`).
- **Assistant brain and model routing:** connects to configured model providers. The example configuration uses Ollama for local models.
- **Tools and task handling:** integrated tool modules and task-planning components.
- **Proactive scheduler:** supports configured reminders and briefings.
- **Desktop automation components:** can interact with the local Windows desktop when the required packages and permissions are available.
- **Optional voice modules:** speech input/output and wake-word support are present in source, but require additional packages, local speech models, audio hardware and provider configuration.

**Important status note:** These are capabilities present in the imported source baseline, not a claim that every integration has been acceptance-tested on every PC. Voice, provider integrations, desktop actions and local model responses must be configured and tested on the target computer. The Learning Hub/social connectors, secure tunnel, attachment-analysis extension, Freebuff MCP bridge and tenant-isolation work are not part of the current merged baseline.

## USB pendrive setup and launch (Windows)

Keep the repository folder on the pendrive as `E:\HARRY` (replace `E:` with the actual drive letter).

### Requirements on each Windows computer

- Git installed (needed to clone or update).
- Python 3.10 installed and available through the Windows `py` launcher.
- Internet access during clone, updates and first-time dependency installation.
- Ollama running with a model configured in `config.json` if you want local LLM-powered responses.

HARRY's source files and `config.json` stay in the pendrive folder. The launcher stores the Python virtual environment and installed packages under the current Windows user's `%LOCALAPPDATA%\HARRY\venvs` folder, not inside the HARRY repository. Each computer therefore prepares its own runtime once.

### 1. Clone HARRY to the pendrive (one time)

```powershell
git clone https://github.com/harishparlapati-design/HARRY.git E:\HARRY
```

### 2. New device — first-time setup and run

Use this the first time you run HARRY on a Windows computer. It creates that computer's Python environment, installs the local requirements, creates `config.json` on the pendrive if missing, and starts HARRY.

```powershell
cd E:\HARRY; .\run.ps1 -Setup
```

### 3. Already-used device — normal run

Use this after setup has already completed on that same computer. It reuses that computer's installed environment and starts HARRY without updating GitHub files.

```powershell
& "E:\HARRY\run.ps1" -Run
```

### 4. New device — update the pendrive, first-time setup and run

Use this when the HARRY files are already on the pendrive, but this Windows computer has never been set up. The Git pull updates the HARRY repository **on the pendrive**. Then `-Setup` creates this computer's Python environment, installs the required packages and starts HARRY.

```powershell
git -C E:\HARRY pull --ff-only origin main; & "E:\HARRY\run.ps1" -Setup
```

### 5. Already-used device — update the pendrive and run without reinstalling

Use this when HARRY has already been set up on this same Windows computer. The Git pull updates the HARRY repository **on the pendrive**. Then `-Run` reuses the existing environment and starts HARRY. It does not reinstall packages or download dependencies again.

```powershell
git -C E:\HARRY pull --ff-only origin main; & "E:\HARRY\run.ps1" -Run
```

### If PowerShell blocks the script

Run this once in the same PowerShell window, then retry the selected launch command:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

### Running HARRY

The default launcher starts HARRY's terminal chat and local dashboard. Open:

```text
http://127.0.0.1:8765
```

Keep the terminal window open while using HARRY. Press `Ctrl+C` or enter `exit` in the terminal chat to stop the session.

## Data and portability notes

- Keep `config.json`, personal files and any user data on the pendrive if you want to carry them with HARRY. Back up the pendrive regularly.
- Do not store API keys or private personal data in a public GitHub repository. HARRY is currently public; use environment variables for secrets and change repository visibility if private data is involved.
- The Windows Python environment is per-computer and is stored outside the repository. It must be created separately on each new computer.
- Git updates change tracked repository files on the pendrive. Keep personal data and configuration out of tracked source files; the local `config.json` is intended to remain untracked.
- A USB drive cannot update itself while offline. Step 4 or 5 requires internet access to fetch GitHub changes.
- HARRY runs locally on the connected computer; it is not hosted on the internet. The dashboard is available only while HARRY is running on that computer.

## Developer and verification notes

See [Windows local run guide](docs/LOCAL_RUN_WINDOWS.md) and [implementation status](docs/IMPLEMENTATION_STATUS.md). CI passing for the imported baseline does not replace a real startup and feature-acceptance test on the target Windows machine.
