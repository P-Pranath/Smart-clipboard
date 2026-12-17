# Smart clipboard

Windows 10/11, Python 3.10+. Runs locally while its console is open. No hosting or startup task required. It uses the Gemini Developer API (gemini-3.1-flash-lite). Enter your API key at the hidden prompt or set GEMINI_API_KEY (or GOOGLE_API_KEY) before starting.

## Start from Command Prompt (CMD)

This workspace is already set up. From `C:\OneDrive\Desktop\VS-gpt\Tools`, run this command.

```cmd
smart-clipboard\.venv\Scripts\python.exe smart-clipboard\clipboard_tool.py
```

From any folder, use the full paths.

```cmd
"C:\OneDrive\Desktop\VS-gpt\Tools\smart-clipboard\.venv\Scripts\python.exe" "C:\OneDrive\Desktop\VS-gpt\Tools\smart-clipboard\clipboard_tool.py"
```

## Start from PowerShell

From the `smart-clipboard` folder, run this command.

```powershell
.\.venv\Scripts\python.exe clipboard_tool.py
```

## First-time setup only

For a fresh install, run these commands from the `smart-clipboard` folder in CMD or PowerShell before starting the tool.

```cmd
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Use the shortcuts

Minimize the console, highlight text in an app that supports Ctrl+Insert, press a shortcut and release it. Wait for the sound or check the console for "Ready to paste." Paste with Ctrl+V.

| Ctrl+Shift plus | Action |
| --- | --- |
| F8 | Summarize |
| F9 | Translate to English |
| F10 | Fix grammar |
| F11 | Quit and release shortcuts |

To translate to Hindi, run `set "TRANSLATE_TO=Hindi"` in CMD or `$env:TRANSLATE_TO = 'Hindi'` in PowerShell before starting. GEMINI_MODEL overrides the model.

Each action simulates Copy, replacing your previous clipboard even if the API fails. Some editors copy the whole line when nothing is selected. Select explicitly and avoid sensitive content. Up to 12,000 characters go to Google Gemini immediately. The script checks that the foreground app owns the new copy, so some apps may be unsupported. It discards the answer if it detects a newer copy. It never auto-pastes.

These four shortcuts can override app shortcuts while running. If Windows refuses a registration the script exits. Extra requests during processing are ignored.
