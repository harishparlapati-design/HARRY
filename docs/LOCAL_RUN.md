# Run HARRY locally (Windows)

## Important current status

The `HARRY` repository is currently the project knowledge/governance repository. Its current `main` branch does **not** yet contain the runnable assistant application from `AI-ASSITANYT`. Therefore, cloning `HARRY` alone and running `python harry.py` will not work yet.

The assistant source currently lives in:

- https://github.com/harishparlapati-design/AI-ASSITANYT

The planned destination is this HARRY repository. The code migration and integration must be completed and tested before HARRY can be launched from this repository.

## Temporary way to inspect/run the existing source

These steps run the existing source repository, **not this HARRY repository**.

1. Install Git and Python 3.10 or a compatible version required by the source project.
2. Open PowerShell in the folder where you want the source checkout.
3. Clone the source repository:

   ```powershell
   git clone https://github.com/harishparlapati-design/AI-ASSITANYT.git
   cd AI-ASSITANYT
   ```

4. Create and activate an isolated Python environment:

   ```powershell
   py -3.10 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install --upgrade pip
   ```

5. **Do not guess/install dependencies yet.** The source repository's root does not currently provide a verified `requirements.txt`, and the assistant expects local runtime assets (including a Vosk model directory and a voice-profile file). Its wake-word module may also require a provider access key and model file. These must be documented and supplied securely before launch.
6. The inspected source entry point is `harry.py`. Do not run it until its dependencies, required assets, configuration and safety-sensitive actions have been reviewed.

## After migration into HARRY

Once the assistant code has been migrated, dependencies and configuration documented, and Windows tests pass, this guide will be updated with the verified HARRY-only commands, expected local URL (if a web UI is included), and troubleshooting steps.

## Safety and privacy

- Never commit API keys, passwords, OAuth tokens, private keys, voice samples, biometric voice profiles, or personal runtime data.
- Do not copy the source repository's `venv` into HARRY. Recreate environments from a reviewed dependency manifest.
- Treat voice similarity as a convenience signal, not secure authentication.
- Review any tool that executes shell commands, opens applications, modifies files, or shuts down the PC before enabling it.
