[Español](README.md) | **English**

# Ctrl+IA

Ctrl+IA is a chat interface for Windows, accessible with a screen reader and the keyboard, for the AI coding agents you use on your computer: Claude Code, Codex, Antigravity CLI, ACP agents such as Gemini CLI or GitHub Copilot CLI, and Ollama, plus agents that work on another computer over SSH. It brings all your conversations together in a single window, designed from the start for NVDA, JAWS and Narrator. It is not an AI model: it opens each agent's official program with the account you are already signed in to.

- Author: Héctor J. Benítez Corredera.
- Current version: 1.8.0.
- Download: <https://github.com/hxebolax/CtrlIA/releases/latest>.
- License: GNU GPL version 3.

This document has two parts: the first is for people who use Ctrl+IA, and the second is for those who want to build it, translate it or contribute.

## For users

### What Ctrl+IA is

An AI coding agent does more than chat: it reads your project's files, changes them and runs commands. Each company offers its own agent with its own program, and not all of them work well with a screen reader. Ctrl+IA brings them together in a single interface: a session list, a message list and a reply box, with no button bars and everything in menus and keyboard shortcuts.

What you do is billed as if you used the agent directly, usually within your subscription. Ctrl+IA is free and never uses paid API keys on its own.

| Agent | Company | What you need |
| --- | --- | --- |
| Claude Code | Anthropic | Your Claude subscription |
| Codex | OpenAI | Your ChatGPT account |
| Antigravity CLI (also opens Antigravity IDE and its app) | Google | Your Google subscription |
| Gemini CLI | Google | A business license or a paid API key |
| Other ACP agents: GitHub Copilot CLI, OpenCode, Goose, Qwen Code, Kilo Code, Cline and any you add | Various | Each agent's own account |
| Ollama (models on your computer, chat only) | Ollama | None; free |

The other ACP agents are hidden at first and can be shown in Preferences, Agents. Claude Code, Codex and other agents can also work on a Mac, a Linux computer or another Windows computer you connect to over SSH.

### What you can do

#### Talk to the agents

- Create a session with Ctrl+N: choose the agent, the project folder, the model, the effort and the permission mode (what it can do without asking you).
- Optionally work in an isolated copy of the repository on a new git branch, without touching your usual copy.
- Type in the reply box, where Enter starts a new line and Ctrl+Enter sends. What you send while the agent is working waits in a queue; Ctrl+Shift+Enter interrupts it and hands over your message right away, and Ctrl+Alt+Enter adds a note to the running turn without stopping it (Claude Code and Codex).
- Attach files and images with Ctrl+Shift+F, by dragging them from File Explorer or by pasting them with Ctrl+V.
- Pick up here, with "Continue here" (Ctrl+Shift+N), a conversation started in the terminal or in the agent's app, and fork or retry from any message without touching the original.
- Ask a quick question that is not added to the session ("Ask aside", Ctrl+Alt+S), compact the conversation, choose slash commands (Ctrl+/) and save message templates.

#### Read and listen to the replies

- Hear each reply as it arrives, through your screen reader or, without one, with the Windows voice, without formatting marks. Optionally, sentence by sentence while the agent is writing it.
- Open a message with Enter in a formatted viewer (real headings, lists and tables for your screen reader) or as plain text to read it line by line, and read the whole conversation as one page with a heading per message (Ctrl+Alt+L).
- Change the message view with F11 (only the replies, only your messages, the actions or the errors), jump between replies with F12, mark favorite messages and quote an excerpt in your reply with Ctrl+R.
- Gather in the session lists (Ctrl+Shift+I) the code blocks, links, changed files, commands run, agent tasks, subagents, errors, commits and uncommitted git changes.
- Search within a session (Ctrl+F) or in all of them at once (Ctrl+Shift+S).

#### Answer permissions, questions and plans

- When the agent needs a permission, asks you a question or proposes a plan, a sound plays, the session changes to "Needs you" and, if you are in another program, you get a Windows notification. Ctrl+Shift+A opens the request with all its details.
- Enter always chooses the harmless option (deny, don't answer or keep planning): an extra Enter never authorizes anything. Ctrl+IA never answers for you.
- Questions the agent writes at the end of its reply are answered in the same dialog, with their options to choose with the arrow keys.
- "Session permissions" (Ctrl+Shift+M) shows what the agent can do without asking you and lets you remove it.

#### Organize your sessions

- Choose the list columns and their order, and hear each column separately with Ctrl+1 to Ctrl+0.
- Narrow the list with views (sessions that need you, that are working or that have unread replies, by agent, by computer...), sort it and filter it by text.
- Mark favorites, hide sessions, mark them as finished and gather them into groups (Ctrl+G), and see how much space each one takes in the session report (Ctrl+I).
- See, read-only, the conversations you already have in the terminal and in the Claude Code, Codex, Antigravity and Ollama apps. Ctrl+IA also keeps a copy of the Claude Code ones, so you don't lose them when Claude Code deletes them.

#### Files, git and GitHub

- Restore the files in the folder to how they were before any of your messages (Ctrl+Alt+Z) and redo it later. Ctrl+IA keeps those snapshots in a separate repository that never touches yours.
- Clone a GitHub repository and start a session in it.
- Follow the PR the agent opens: Ctrl+IA tells you when its automatic checks fail or pass, reads you the failure and prepares the message for the agent to fix it.

#### Several agents at once

- Send a reply to another session, of any agent, with Ctrl+Alt+R: for example, so that Codex reviews what Claude has done.
- Let two sessions talk to each other on their own for a few turns (Ctrl+Alt+Shift+R), with templates such as builder and reviewer, second opinion, debate, or plan and execution, and approve each handoff manually if you want. Permission requests still come to you.

#### Skills, tools and agent settings

- Keep a catalog of skills (folders with a SKILL.md file with instructions for a specific job) in the skill manager (Ctrl+Alt+G) and choose in each session which ones it uses, with any agent. It comes with 14 examples for building accessible wxPython applications.
- Install, sign in to and update each agent from Tools, "Installed agents...".
- Change each agent's settings (Ctrl+Shift+W) in an accessible list, with an explanation of each option and no risk of breaking its file.
- View and edit the instruction files, global and per project, and the memory each agent reads (Ctrl+Shift+K), and create memories and subagents.
- Check the tools the agent has loaded (Ctrl+Alt+H), reconnect or disable its MCP servers (Ctrl+Alt+M) and follow its background subagents and commands live (Ctrl+Alt+A).

#### Agents on another computer over SSH

- Control the agents and projects on a Mac, a Linux computer or another Windows computer (with its OpenSSH server) from Windows, with your screen reader. Claude Code and Codex are stable; Gemini CLI, Antigravity CLI, custom ACP agents and Ollama through a tunnel are experimental.
- Ctrl+IA connects only with your SSH key, never with passwords, and checks the computer step by step, with the fix for each problem.

#### Usage, limits and notices

- See the context used in the status bar, and the tokens and equivalent cost in "Usage and limits" (Ctrl+Shift+U).
- Check the usage limits of all your accounts at once and when they reset (Ctrl+Shift+Y), without using up quota, with a warning when you go over 90%.
- Get every notice by voice, on the braille display, in the status bar and in the notice history (Ctrl+Shift+H), with sounds you can replace with your own.

#### Export, import and backups

- Export a session as Markdown, a web page or text (Ctrl+E), or many at once, each in its own file or in a .zip to take them to another computer and import them there.
- Import BasiliskLLM (.bskc) and VoLlama (.json) conversations to read them and continue them with the agent of your choice.
- Make backups, encrypted if you want and scheduled daily or weekly, of your agents' history, memory and settings and of your Ctrl+IA data, and restore them on another computer.

#### Customize Ctrl+IA

- Adjust in Preferences (Ctrl+,) what is read aloud, the notices, the sounds, the window layout, the color theme and much more.
- Change the key of any menu action in Tools, "Keyboard shortcuts...", and find any action by its name with Ctrl+Shift+F10.
- Press Ctrl+H on any control to find out what it does.

### What's new

Version 1.8.0 adds:

- **Ctrl+IA in English:** the interface and all the documentation. Choose the language in Preferences, General, "Interface language".
- **Protection against Fable usage credits in Claude Code:** Fable is offered only with the plans that include it. If a turn with Fable starts being billed in usage credits, Ctrl+IA stops it and tells you, and before the next message it asks whether you want to use usage credits, switch models or cancel.
- **"Approve without starting yet"** for Claude Code plans: you accept the plan without the agent starting to change anything.
- **Resend when the usage limit resets:** if a usage limit cuts the turn short, Ctrl+IA sends your message again when the limit resets. Ctrl+. cancels it, and it can be turned off in Preferences, Agents.
- **Messages suggested by Claude:** if you turn it on in Preferences, Agents, the next message Claude suggests appears in the empty reply box, ready to send or change.
- **The agent knows what isn't available here,** such as computer use or its desktop app's browser, and doesn't ask you to turn on something that doesn't exist in Ctrl+IA.
- **Shift+Enter** types a normal line break, with no strange characters in the message.
- **The formatted viewer falls back to plain text** if it stops responding, instead of staying blank.
- **A sound when you reach the top or bottom of a list.**
- **Import VoLlama conversations.**
- **Text attachments in any encoding with Ollama,** such as UTF-16 or Windows-1252.
- **Saved Codex resets** in your account usage limits.
- **"About Ctrl+IA"** says which build it is: commit, branch and date.

And since 1.7.1, Ctrl+IA warns you if it is inside OneDrive or another folder that syncs with the cloud, and closes cleanly when you shut down or restart Windows.

The full list of changes is in [docs/en/changelog.md](docs/en/changelog.md).

### Requirements

- 64-bit Windows 10 or 11.
- A screen reader if you use one (NVDA, JAWS or Narrator). Without one, Ctrl+IA speaks with the Windows voice, and you can silence it if you can see the screen.
- At least one agent installed and signed in. Ctrl+IA helps you install them from Tools, "Installed agents...".
- An Internet connection, except with Ollama.
- For some features:
  - Git for Windows: undoing file changes and the isolated copy.
  - `gh`, the GitHub command-line tool, after running `gh auth login` once: cloning repositories and following PRs.
  - Node.js: installing Codex, Gemini CLI and other ACP agents.
  - The OpenSSH client that comes with Windows: agents on another computer.

### Download and install

1. Go to the latest release page: <https://github.com/hxebolax/CtrlIA/releases/latest>.
2. Download the `CtrlIA_v<version>.zip` file, for example `CtrlIA_v1.8.0.zip`.
3. Extract the whole ZIP into a folder that doesn't sync with the cloud, for example `C:\CtrlIA`. This creates a `CtrlIA` folder.
4. Open `CtrlIA.exe`. If Windows SmartScreen warns you, choose "More info" and "Run anyway".

Ctrl+IA is portable: it doesn't install anything or touch the Windows registry. Everything it saves (settings, sessions and logs) is in the `data` folder, next to the program.

- To take it to another computer, copy the whole folder, including `data`.
- To uninstall it, delete the folder. Copy `data` first if you want to keep your sessions.
- Don't put it in OneDrive, Dropbox, Google Drive or any other synced folder: those programs lock files while they upload them and can leave updates half done. On many computers, Documents and the Desktop are inside OneDrive.

### Getting started

1. **Check your agents:** Tools, "Installed agents...". If one is missing, "Install" (Alt+I); if it isn't signed in, "Sign in" (Alt+S).
2. **Create a session:** press Ctrl+N, choose the agent and your project folder, and press "Create session".
3. **Type and send:** in the reply box (Alt+3), Enter starts a new line and Ctrl+Enter sends.
4. **Read the reply:** Ctrl+IA reads it as it arrives. Alt+2 goes to the message list, and Enter opens the message in the viewer.
5. **Answer a permission request:** when the sound plays, press Ctrl+Shift+A, read the details and choose.

Alt+1, Alt+2 and Alt+3 take you to the session list, the message list and the reply box. If you don't know what a control does, press Ctrl+H on it.

### Signed automatic updates

Ctrl+IA checks for new versions once a day on its server and on GitHub, and also whenever you want with Help, "Check for updates...". If there is one, it shows you what's new and installs it with "Update now":

- Before installing, it checks that the package is digitally signed and that the file arrived intact. If not, it doesn't install it.
- It replaces the program files, never your data.
- When the download finishes, it asks you only once whether you want to restart to apply it. With "Later", the download is kept for whenever you want.
- If the new version doesn't start, it goes back to the previous one on its own.

You can turn off automatic checking in Preferences, General. To update manually, download the new ZIP and extract it over the program folder.

### Languages

Ctrl+IA is available in Spanish and English. Choose the language in Preferences, General, "Interface language":

- "Automatic" (the default): the Windows language, if Ctrl+IA has it; otherwise, Spanish.
- "Spanish" or "English".

The change takes effect when you restart Ctrl+IA. The user guide (F1), the keyboard shortcut list and the release notes open in the chosen language.

### Privacy

- Ctrl+IA has no servers for your data. Each agent sends your messages to its company, just as it does from its own program. With Ollama they never leave your computer, and over SSH they travel encrypted.
- It doesn't store passwords, keys or credentials: each agent uses its own account and handles its own sign-in, and SSH uses your key.
- It never uses paid API keys on its own: if Claude Code were about to use one, Ctrl+IA stops the message and tells you.
- The only connection it makes on its own is to check for updates, and you can turn that off.
- When writing its logs, it removes the keys and sensitive data it recognizes.

### Documentation

- **User guide:** inside the program with F1, or in [docs/en/manual.md](docs/en/manual.md) (in Spanish, [docs/manual.md](docs/manual.md)).
- **Keyboard shortcut list, window by window:** with Ctrl+F1, or in [docs/en/teclas.md](docs/en/teclas.md) (in Spanish, [docs/teclas.md](docs/teclas.md)).
- **What's new in each version:** in Help, "What's new in this version", or in [docs/en/changelog.md](docs/en/changelog.md) (in Spanish, [docs/changelog.md](docs/changelog.md)).

Every document can be navigated by headings with a screen reader.

### Help and bug reports

- Check the user guide (F1) first: it explains every feature and the most common problems in its troubleshooting section.
- To report a bug, use Help, "Report a bug...". Ctrl+IA prepares a report with the versions of the program, Windows and your agents and your screen reader, without your accounts, paths or messages. Read it and press "Open an issue on GitHub": nothing is published until you submit it yourself.
- You can also open an issue directly at <https://github.com/hxebolax/CtrlIA/issues>, for bugs and for suggestions. Say what you did, what you expected and what happened.
- If you are asked for more information, Tools, "Create a diagnostic package..." prepares a ZIP with the logs, without your messages, sessions, settings or keys.

### Support the project

Ctrl+IA is free. If you find it useful and want to support its development, you can make a donation on PayPal: <https://www.paypal.com/paypalme/hjbcdonaciones>, or from the program, in Help, "Buy me a coffee if you like my work".

## For developers

### Technologies

- **Python 3.15**, 64-bit (`pyproject.toml` requires `>=3.15`).
- **wxPython 4.3** for the interface.
- **cx_Freeze** to build the executable, with the Visual C++ runtimes included.
- Program dependencies ([requirements.txt](requirements.txt)): wxPython, accessible_output2 (speech through the screen reader), markdown, requests, cryptography (update signatures), tomlkit and pyzipper.
- Development dependencies ([requirements-dev.txt](requirements-dev.txt)): cx_Freeze, pytest, pytest-cov, ruff and comtypes.
- Translations with gettext, using the project's own tools, which only need the standard library.

You need 64-bit Windows 10 or 11 and Git for Windows. For thorough testing, a screen reader (NVDA or JAWS) and at least one agent installed; the automated tests don't need any.

The source code, its comments and the architecture document are in Spanish, the project's base language.

### Project structure

| Path | Contents |
| --- | --- |
| `main.py` | Entry point and startup order |
| `app/core/` | Core without UI: portable paths, version, logging, settings, SQLite database, background tasks, networking and translations |
| `app/services/agentes/` | One adapter per agent (Claude Code, Codex, Antigravity, ACP, Ollama and SSH) on a common contract |
| `app/services/` | Session manager, history from other programs, agent settings, skills, export and import, backups and updater |
| `app/ui/` | Main window, dialogs, notices and the accessibility layer |
| `app/puente_mcp.py` | MCP bridge that gives the agents Ctrl+IA's own tools |
| `data/` | Resources that ship with the program: sounds, icon, translations and example skills |
| `docs/` | User guide, keyboard shortcuts and release notes in Spanish; `docs/en/`, in English; and the architecture |
| `tests/` | pytest tests and agent fakes in `tests/fakes/` |
| `tools/` | Quality checks, translations, packaging, and sound and icon generators |
| `setup_cx.py` | cx_Freeze build |
| `entorno.bat` | Environment management: create, install, run, test and build |

The full architecture, with what each module does, the design decisions and the invariants that must not be broken, is in [docs/arquitectura.md](docs/arquitectura.md) (in Spanish). Read it before changing anything.

### Set up the environment

Install 64-bit Python 3.15 (for example, with `py install 3.15` or from python.org) and Git for Windows. Then:

```bat
git clone https://github.com/hxebolax/CtrlIA.git
cd CtrlIA
entorno.bat crear
```

`entorno.bat crear` creates the `.venv` virtual environment with `py -3.15` and installs `requirements.txt` and `requirements-dev.txt`. If the environment already exists, `entorno.bat instalar` only installs the dependencies.

Without arguments, `entorno.bat` opens an accessible numbered menu. With an argument, it runs that command and exits with code 0 if everything goes well. Run every command from the project root (the command names are in Spanish):

| Command | What it does |
| --- | --- |
| `entorno.bat crear` | Creates or repairs `.venv` and installs the dependencies |
| `entorno.bat instalar` | Installs the dependencies in the existing environment |
| `entorno.bat actualizar` | Updates the dependencies to the latest allowed version |
| `entorno.bat ejecutar` | Runs Ctrl+IA from source, without a console |
| `entorno.bat depurar` | Runs with a console, `-X dev` and detailed logging |
| `entorno.bat pruebas` | Runs the tests |
| `entorno.bat compilar` | Checks and compiles the translations, builds with cx_Freeze and packages |
| `entorno.bat compilar-debug` | Builds with a console to see errors (not for distribution) |
| `entorno.bat empaquetar` | Only packages an existing build |
| `entorno.bat comprobar` | Checks that the built version starts |
| `entorno.bat limpiar` | Deletes `build`, `dist` and the caches (doesn't touch `.venv` or `data`) |
| `entorno.bat datos` | Opens the `data` folder |
| `entorno.bat registros` | Opens the `data\logs` folder |
| `entorno.bat diagnostico` | Python, wxPython and cx_Freeze versions, and whether NVDA or JAWS are running |
| `entorno.bat congelar` | Saves the exact installed versions in `requirements-lock.txt` (a local file) |

### Run from source

```bat
entorno.bat ejecutar
entorno.bat depurar
```

You can also run `.venv\Scripts\python.exe main.py` directly. With `--comprobar-arranque`, the program starts without a window and exits with code 0.

When run from source, data is saved in the project's `data` folder, which is not under version control except for the program's resources. Two environment variables help with testing:

- `APP_DATA_DIR`: uses another data folder.
- `APP_IDIOMA`: forces an interface language without changing the settings, for example `set APP_IDIOMA=en`.

### Tests

```bat
entorno.bat pruebas
```

This is the same as `.venv\Scripts\python.exe -m pytest tests -q`.

- The tests never show windows, never speak, never touch the real `data` folder and don't go online.
- The agents are replaced by fakes in `tests/fakes/`, so you don't need any of them installed.
- By default, tests marked `red` (they need the Internet) and `interfaz` (they show windows or send keystrokes) are skipped. Run them with `-m red` or `-m interfaz`, and exclude the slow ones with `-m "not lento"`.
- Coverage: `.venv\Scripts\python.exe -m pytest --cov`.
- The few tests that depend on resources only the official release publisher has skip themselves.

### Quality checks

Before considering a change finished, all of these must pass without errors:

```bat
entorno.bat pruebas
.venv\Scripts\ruff.exe check app main.py tools tests
.venv\Scripts\python.exe tools\auditoria_rapida.py
.venv\Scripts\python.exe tools\comprobar_teclas.py
.venv\Scripts\python.exe tools\notas_version.py
```

- **`ruff check`:** real errors, silenced exceptions and malformed logging calls. The configuration is in [pyproject.toml](pyproject.toml).
- **`tools\auditoria_rapida.py`:** code anti-patterns, such as silenced errors, requests without a timeout, `shell=True`, paths outside the portable folder, controls that aren't accessible, threads that touch the UI, or secrets. Justified exclusions go in `.auditoria-ignorar` or in a `# auditoria: ignorar REGLA - motivo` comment.
- **`tools\comprobar_teclas.py`:** that the shortcuts in the code match those in `docs/teclas.md`, with no duplicates in the same window.
- **`tools\notas_version.py`:** that the current version has its notes in `docs/changelog.md`.

### Build and package

```bat
entorno.bat compilar
entorno.bat comprobar
```

`entorno.bat compilar` runs three steps and stops at the first one that fails:

1. **Translations** (`tools\antes_de_compilar.py`): checks that every text in the code can be extracted and that every `.po` catalog has them translated, and compiles the `.po` files to `.mo`.
2. **Build** (`setup_cx.py build`): creates `build\CtrlIA\` with `CtrlIA.exe` (no console), `ctrlia-mcp.exe` (the MCP bridge), the libraries, the Visual C++ runtimes and a clean `data` folder with the sounds, the icon, the translations, the example skills and the documentation in each language.
3. **Packaging** (`tools\empaquetar.py`): checks with `tools\verificar_build.py` that the build is complete and has no personal data, compresses it into `build\CtrlIA_v<version>.zip` and writes the signed `build\version.json` manifest the updater uses.

Details:

- The version comes from `APP_VERSION` in `app/core/version.py`; the one in `pyproject.toml` must match, and a test checks it.
- `setup_cx.py` copies only its allowlist of folders from `data/` and stops if someone adds a personal folder.
- Only the publisher of the official releases can sign the manifest. On any other computer, packaging stops at that step, but `build\CtrlIA\` is complete and can be used or zipped as is. That build will still offer the official updates; if you don't want that, turn off automatic checking in Preferences, General.
- `entorno.bat comprobar` starts `build\CtrlIA\CtrlIA.exe --comprobar-arranque` with a separate data folder, so the distribution stays clean.

### Translate Ctrl+IA into another language

The code's language is Spanish, and the other languages are translated with gettext (domain `ctrlia`, catalogs in `data/locales/<language>/LC_MESSAGES/`). The tools only need the standard library:

1. Extract the texts from the code into `data\locales\ctrlia.pot`:

   ```bat
   .venv\Scripts\python.exe tools\extraer_cadenas.py
   ```

2. Create the catalog for the new language, for example French (`data\locales\fr\LC_MESSAGES\ctrlia.po`), or update the existing ones:

   ```bat
   .venv\Scripts\python.exe tools\actualizar_po.py --nuevo fr
   .venv\Scripts\python.exe tools\actualizar_po.py
   ```

3. Translate the `.po` file with Poedit or any catalog editor.
4. Compile it to `.mo`:

   ```bat
   .venv\Scripts\python.exe tools\compilar_traducciones.py
   ```

5. Try it without changing the settings:

   ```bat
   set APP_IDIOMA=fr
   entorno.bat ejecutar
   ```

6. Translate the documentation in `docs/<language>/`: `manual.md`, `teclas.md` and `changelog.md`, as in `docs/en/`.

Good to know:

- `extraer_cadenas.py` reports an error if `_()` receives something that isn't a string literal, such as an f-string or a `.format()` inside it. A `# Traductores: ...` comment right above the call reaches the translator.
- When updating, existing translations are kept. A text that changes slightly is proposed as approximate ("fuzzy") and isn't used until it is reviewed.
- `compilar_traducciones.py` skips approximate or untranslated entries (they show in Spanish), doesn't compile a translation that loses placeholders such as `{nombre}`, and warns if the number of `&` access keys changes.
- `entorno.bat compilar` stops if a catalog doesn't have every text in the code translated.
- To make the language selectable in Preferences, add it to the "Interface language" option (`general.idioma`, in `app/ui/dialogo_preferencias.py`). To ship its documentation in the build, add its code to `IDIOMAS_DOCUMENTACION` in `setup_cx.py`.

### Contribution guidelines

Contributions are welcome. If the change is large, open an issue first to discuss it, and send it as a pull request from your fork of the repository.

- **Language:** code, comments, logs and commit messages are written in Spanish (Spain). Interface texts are written in Spanish and marked with `_()` so they can be translated.
- **Accessibility, always checked with a screen reader:**
  - Each control's label is created right before the control.
  - The same `&` access key is never repeated in a window or a menu.
  - Every control has its Ctrl+H help.
  - No `wx.MessageBox` or native message boxes: use the dialogs in `app.ui.accesibilidad.dialogos`.
  - Actions go in menus and keyboard shortcuts, not in button bars.
  - Nothing exists only as speech: every notice goes through `app/ui/avisos.py`, which also sends it to the history, the status bar and braille.
  - Every list has a context menu.
- **Tests without windows:** never `Show()`, a real `MainLoop()` or visible `SetFocus` calls. There is a single `wx.App` for the whole session (the `app_wx` fixture in the conftest) and speech is muted. Every fixed bug comes with its test.
- **Documentation in the same change:** any interface change is documented in `docs/manual.md` (only for users, with no programming), in `docs/teclas.md` and in `docs/changelog.md`, and in their versions in `docs/en/`.
- **Checks:** all of those in "Quality checks", without errors.
- **Invariants:** respect those in [docs/arquitectura.md](docs/arquitectura.md); among them, never answer permission requests for the user, never write to other programs' sessions, never use API keys and never distribute personal data.
- **Code style:** tabs and lines of up to 140 characters.

## License

Ctrl+IA is free software: you can redistribute it and modify it under the terms of the GNU General Public License (GNU GPL), version 3, as published by the Free Software Foundation. It is distributed in the hope that it will be useful, but without any warranty. The full license text is in the [LICENSE](LICENSE) file.

The AI agents Ctrl+IA works with are programs from their respective companies, with their own licenses and terms of use. Ctrl+IA doesn't include them and isn't affiliated with them.
