# Terminal Ladder

Terminal-first training product that takes users from basic command-line navigation to confident system investigation and automation.

## Features

- **Cross-Platform:** Detects OS and launches the appropriate shell (Bash/Zsh on Mac/Linux, PowerShell on Windows).
- **Safe Labs:** Each mission runs in a disposable temporary directory.
- **Mission-Based Learning:** YAML-defined missions with setup, tasks, and state-based validation.

## Quick Start

1. Install dependencies:
   ```bash
   uv pip install -e .
   ```

2. Check your environment:
   ```bash
   terminal-ladder info
   ```

3. Run the first mission:
   ```bash
   terminal-ladder run navigation-101
   ```

## Creating Missions

Add new YAML files to the `missions/` directory. Each mission must define `payloads` for different platform/shell combinations.

Example Payload:
```yaml
windows_powershell:
  setup: "Set-Content -Path 'secret.txt' -Value 'Key=789'"
  task: "Find the file named 'secret.txt' and output its contents."
  validation: "($LASTEXITCODE -eq 0) -and (Get-Content secret.txt | Select-String '789')"
```
