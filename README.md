# Ultron 0.5 • Windows preview

An original personal assistant prototype with an animated particle sphere, optional voice input and spoken replies, a local task list and a single countdown. This standalone build adds a limited Windows Pilot and browser-based wake phrase. It does not include the original OpenUltron engine or a native overlay.

## Windows x64 installer

[Download Ultron-0.5-Full-Offline-x64.exe](https://github.com/theminerislandcompany-collab/Ultron/raw/refs/heads/main/Ultron-0.5-Full-Offline-x64.exe) · [SHA-256](SHA256SUMS)

### Install and launch

1. Close older copies. If you installed the 0.1 or 0.2 preview, run **Uninstall Ultron Preview** first. Version 0.5 uses a separate directory. Your browser task data stays in the same browser profile.
2. Run the offline setup wizard. Choose whether to add a desktop shortcut. The installer places the app and a private copy of Python 3.14.11 in `%LOCALAPPDATA%\Programs\Ultron`. It does not change your system Python or PATH.
3. Open **Ultron** from Start. The app runs on 127.0.0.1:8771 and opens your default browser. Edge or Chrome is recommended for dictation. Use **Quit Ultron** at the bottom of the dashboard before installing updates or uninstalling. Closing a browser tab alone leaves the local server running. Reopening Ultron brings the dashboard back.
4. To uninstall, use Windows Settings → Apps → Installed apps → Ultron → Uninstall. Browser data remains.

The preview is unsigned. Windows may warn or block it. Verify the download with `Get-FileHash .\Ultron-0.5-Full-Offline-x64.exe` in PowerShell and compare against SHA256SUMS. Installation and local commands work offline. Cloud services need internet access and credentials.

### Build

On Linux with NSIS 3.11 and Python 3.11+, run `python installer/build.py`. The script verifies the SHA-256 of the official Python embeddable ZIP and bundles the runtime including its license. Set ULTRON_RUNTIME_ZIP to use a local archive. MAKENSIS can point to the compiler executable. Verify extracted runtime files against that ZIP and test install, launch, quit, relaunch and uninstall on Windows x64 before production rollout.

## Conversation and delivery

Ultron · Cinematic is the default. Open **Settings → Conversation style** to switch to Direct for neutral answers. Applying settings clears model context and turns Voice off. Press Voice to resume spoken replies. Choose an installed browser voice or your own ElevenLabs voice and use Preview voice to compare the two delivery styles. The app adjusts pacing and expression. It includes no actor recordings or cloned voice. ElevenLabs previews use credits.

- **Local demonstration** Leave AI and Pilot off. Ask “What do you think of humanity?” then “Why?” Try “Who are you?”, “What do you want?”, “What do you think of Stark?” or “You're just a machine.” Local exchanges use a small collection of original lines and follow-ups. Local commands remain available without an API key.
- **Open conversation** Turn Pilot off and AI on. Try “You said my plan was flawed. What would you do differently?” Each model receives the same character direction and recent conversation. Delivery varies by provider and model. Spoken answers favor short phrases. Requests for plain answers, precise formats, or serious help take precedence over the banter.
- **Pilot** The style changes the dialogue only. It gives the model no additional authority over Windows. Pilot commands remain separate from chat.

## Pilot and hands-free mode

To update from 0.3 or 0.4, select **Quit Ultron**, run the 0.5 installer with Desktop shortcut selected, then open the new shortcut and reload the dashboard. The shortcut uses a dedicated blue U icon. Close old dashboard tabs.

- **Hands-free** asks for permission, then restarts browser speech recognition between commands. Say “Ultron, time” or “Ultron” and give a command within eight seconds. Say “Ultron, stop hands-free” to stop. Enable Voice for spoken replies. Opening Settings ends hands-free mode. Keep one dashboard open and active. Speech recognition depends on browser support and may send ambient audio to the browser vendor even before the wake phrase. This is not an offline wake-word detector. Avoid confidential conversations and turn off listening when away.
- **Pilot** accepts typed commands or hands-free requests such as “Ultron, pilot mode, open Notepad”. Each further spoken command needs the wake phrase. Say “Ultron, stop pilot” to return to chat. Pilot runs recognized actions immediately. Unsupported Pilot requests stay local. Pilot does not send email, submit forms, execute arbitrary commands, or interpret model responses as actions.
- Supported apps are Calculator, Paint, File Explorer, Notepad and Task Manager. Open GitHub, YouTube or Google, or say “search YouTube for jazz”. Searches send query text to the selected site.
- Try “add 12 and 30” or “multiply 7 by 8”. The Windows PowerShell helper targets Standard Calculator via UI Automation and clears its current entry. If the helper fails the dashboard can still calculate the answer. Use digits. Set ULTRON_DISABLE_DESKTOP_CONTROL=1 before launch to disable desktop commands.
- Native Windows shell behavior, microphone accuracy and Calculator interaction require testing on the target PC. Browser tests simulate speech events and desktop actions.

## Start from source

Extract the whole ZIP. With Python 3.11 or newer installed, double-click Start.cmd or run `python ultron.py`. Open http://127.0.0.1:8771/ in Edge or Chrome if the browser does not open automatically. Leave the console running. Press Ctrl+C there to stop. No pip packages are needed for the app. Opening index.html directly gives a limited offline preview.

Try `task Review inventory`, `tasks`, `timer 5 min`, `cancel timer`, `time`, `date` or `help`. Done removes a task immediately. Tasks persist in browser local storage for this origin. Clearing browser data erases tasks. Timers and chat are lost on reload. A suspended tab may show a late reminder.

Talk starts one dictation session. Review the transcript and press Send. Microphone access, speech recognition and voices depend on your browser and OS. Speech services may process audio or text remotely. Leave voice features off for confidential material.

## Settings

1. Launch Ultron from Start or run Start.cmd from source. Select Settings. Choose OpenRouter, Gemini, DeepSeek or OpenAI. Enter that provider's API key and click List models, or type an exact model ID. Choose a text chat model. Some models in provider catalogs support other operations only.
2. For ElevenLabs, choose it under Voice service, enter a separate key, then select List voices or paste your voice ID. The list shows up to 100 accessible voices. Preview uses billable speech synthesis. Choose Browser for system speech.
3. Pick a color. Apply settings resets AI context and turns speech off. Use AI on the dashboard to toggle cloud chat, and Voice to enable spoken replies. To switch providers, reopen Settings. The previous chat stays visible but is not included in the new model's context.
4. Pasted keys are held in this tab's memory and sent to the local Python process for each applicable request. Reload or Forget pasted keys to clear them. Only conversation style, provider, model IDs, voice settings, color and tasks persist in browser storage. Never type keys in chat or commit them. For persistent access, the launcher can read OPENAI_API_KEY, OPENROUTER_API_KEY, GEMINI_API_KEY, DEEPSEEK_API_KEY and ELEVENLABS_API_KEY from its environment. Pasted keys take priority. ULTRON_MODEL sets the OpenAI fallback.

When AI is on, the selected service receives unmatched commands and up to four prior AI exchanges. OpenRouter may route requests to downstream providers. When ElevenLabs speech is on, it receives reply text including local responses such as task lists, up to 4,000 characters per response. Usage fees may apply. Switch off Voice before working with private data.

Use on a trusted single-user computer only. Other local processes can reach the loopback server. Do not expose or proxy it to the internet.

## Verification

Run `python -m unittest` and `node test-ui.cjs` (Node 20+). The UI test uses a simulated DOM. For the browser smoke test, install Playwright in a test environment with `python -m pip install playwright`, then `python -m playwright install chromium`. Stop Ultron before running `python smoke.py`. Tests use mocked AI and do not consume API credits.

Before daily use, verify Windows launch and shutdown, microphone permissions, dictation, speech cancellation, AI billing and response behavior, and frame pacing with your normal desktop workload.
