# Terminal Ladder

Terminal-first training product that takes users from basic command-line navigation to confident system investigation and automation.

## Features

- **Cross-Platform:** Detects OS and launches the appropriate shell (Bash/Zsh on Mac/Linux, PowerShell on Windows).
- **Safe Labs:** Each mission runs in a disposable temporary directory.
- **Mission-Based Learning:** YAML-defined missions with setup, tasks, and state-based validation.

## Easy Start (No Setup Required)

If you have Python installed, just run:

- **Windows:** Double-click `run.ps1` (or run `./run.ps1` in PowerShell)
- **Mac/Linux:** Run `bash run.sh`

These scripts will automatically create a virtual environment, install dependencies, and launch the app.

## Professional Installation (Recommended)

If you have [pipx](https://github.com/pypa/pipx) installed:

```bash
pipx install .
```

This installs `terminal-ladder` globally as a command-line tool.

## Manual Setup

1. Create a virtual environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # or .venv\Scripts\activate on Windows
   ```

2. Install:
   ```bash
   pip install -e .
   ```

3. Run:
   ```bash
   terminal-ladder
   ```

Example Payload:
```yaml
windows_powershell:
  setup: "Set-Content -Path 'secret.txt' -Value 'Key=789'"
  task: "Find the file named 'secret.txt' and output its contents."
  validation: "($LASTEXITCODE -eq 0) -and (Get-Content secret.txt | Select-String '789')"
```
