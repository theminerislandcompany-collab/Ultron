# Ultron 0.2 • Windows preview

An original personal assistant prototype with an animated particle sphere, optional voice input and spoken replies, a local task list and a single countdown. This standalone build does not contain OpenUltron source, desktop automation, always-on listening or a native overlay.

## Windows x64 installer

[Download Ultron-Setup-x64.exe](https://github.com/theminerislandcompany-collab/Ultron/raw/refs/heads/main/Ultron-Setup-x64.exe) · [SHA-256](SHA256SUMS)

Close any previous copy. Run the installer and select OK. It installs into `%LOCALAPPDATA%\UltronPreview` and writes launch and uninstall scripts to the current user's Start menu Programs folder. Open **Ultron Preview** from Start or run `%LOCALAPPDATA%\UltronPreview\Start.cmd`. To remove the program, open **Uninstall Ultron Preview** in Start or run its script via Win+R → `shell:programs`. Browser data remains. Installing over an earlier copy replaces the three bundled app files and two menu scripts.

The preview is unsigned. Windows may warn or block it. Verify the download with `Get-FileHash .\Ultron-Setup-x64.exe` in PowerShell and compare against SHA256SUMS. The source ZIP is an alternative. The installer works offline and does not install Python. Without Python 3.11+ it opens the basic HTML dashboard. Full chat requires Python and a separately configured API key.

To rebuild on x86-64 Linux with GCC and GNU binutils supporting i386pep, run `python installer/build.py`. This checks embedded files and simulates setup with mock Windows APIs. A native Windows install / launch / uninstall test is still needed.

## Start from source

Extract the whole ZIP. With Python 3.11 or newer installed, double-click Start.cmd or run `python ultron.py`. Open http://127.0.0.1:8771/ in Edge or Chrome if the browser does not open automatically. Leave the console running. Press Ctrl+C there to stop. No pip packages are needed for the app. Opening index.html directly gives a limited offline preview.

Try `task Review inventory`, `tasks`, `timer 5 min`, `cancel timer`, `time`, `date` or `help`. Done removes a task immediately. Tasks persist in browser local storage for this origin. Clearing browser data erases tasks. Timers and chat are lost on reload. A suspended tab may show a late reminder.

Talk starts one dictation session. Review the transcript and press Send. Microphone access, speech recognition and voices depend on your browser and OS. Speech services may process audio or text remotely. Leave voice features off for confidential material.

## Settings

1. Launch through Start.cmd with Python 3.11+. Select Settings. Choose OpenRouter, Gemini, DeepSeek or OpenAI. Enter that provider's API key and click List models, or type an exact model ID. Choose a text chat model. Some models in provider catalogs support other operations only.
2. For ElevenLabs, choose it under Voice service, enter a separate key, then select List voices or paste your voice ID. The list shows up to 100 accessible voices. Preview uses billable speech synthesis. Choose Browser for system speech.
3. Pick a color. Apply settings resets AI context and turns speech off. Use AI on the dashboard to toggle cloud chat, and Voice to enable spoken replies. To switch providers, reopen Settings. The previous chat stays visible but is not included in the new model's context.
4. Pasted keys are held in this tab's memory and sent to the local Python process for each applicable request. Reload or Forget pasted keys to clear them. Only provider, model IDs, voice settings, color and tasks persist in browser storage. Never type keys in chat or commit them. For persistent access, the launcher can read OPENAI_API_KEY, OPENROUTER_API_KEY, GEMINI_API_KEY, DEEPSEEK_API_KEY and ELEVENLABS_API_KEY from its environment. Pasted keys take priority. ULTRON_MODEL sets the OpenAI fallback.

When AI is on, the selected service receives unmatched commands and up to four prior AI exchanges. OpenRouter may route requests to downstream providers. When ElevenLabs speech is on, it receives reply text including local responses such as task lists, up to 4,000 characters per response. Usage fees may apply. Switch off Voice before working with private data.

Use on a trusted single-user computer only. Other local processes can reach the loopback server. Do not expose or proxy it to the internet.

## Verification

Run `python -m unittest` and `node test-ui.cjs` (Node 20+). The UI test uses a simulated DOM. For the browser smoke test, install Playwright in a test environment with `python -m pip install playwright`, then `python -m playwright install chromium`. Stop Ultron before running `python smoke.py`. Tests use mocked AI and do not consume API credits.

Before daily use, verify Windows launch and shutdown, microphone permissions, dictation, speech cancellation, AI billing and response behavior, and frame pacing with your normal desktop workload.
