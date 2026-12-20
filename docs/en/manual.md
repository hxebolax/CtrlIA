# Ctrl+IA User Guide

This guide explains everything Ctrl+IA does. Each section is a heading: with NVDA or JAWS, H jumps to the next one, and 2 or 3 jump to the headings of that level. Everything is done with the keyboard. F1 opens this guide, and Ctrl+F1 opens the full list of keys, window by window.

## What Ctrl+IA is

Ctrl+IA is a Windows program that brings your conversations with AI coding agents together in a single accessible window. Besides chatting, an agent reads the files of your project, changes them and runs commands. Ctrl+IA works with:

- **Claude Code** (Anthropic), with your Claude subscription.
- **Codex** (OpenAI), with your ChatGPT account.
- **Antigravity** (Google), with your Google subscription: its console (agy), its editor (Antigravity IDE) and its desktop app.
- **Gemini CLI** (Google). Since June 2026 it only works with a business license or a paid API key; with a personal subscription, use Antigravity.
- **Ollama**, to chat with models that run on your computer (chat only, free and with no account).
- **Other ACP agents** (OpenCode, Goose, GitHub Copilot CLI, Qwen Code, Kilo Code, Cline and any you add yourself). They are hidden at first; you can show them in Preferences, Agents.

Ctrl+IA is not an AI model: it opens each agent's official program with the account you are already signed in to. That is why you need the agent installed and signed in, and what you do is charged as if you used the agent directly, usually within your subscription. Ctrl+IA charges nothing and never uses paid API keys on its own.

Agents can work on this computer or on a Mac or Linux computer you connect to over SSH (see “Agents on another computer over SSH”).

## Install and get started

### Requirements

- Windows 10 or 11. A screen reader if you use one (designed for NVDA and JAWS); without one, Ctrl+IA speaks with the Windows voice. If you can see the screen and prefer silence, turn it off in Preferences, Announcements, “Speak with the Windows voice when there is no screen reader”.
- At least one agent installed and signed in (Ctrl+IA helps you install them) and Internet access (except with Ollama).
- For some features: **Git for Windows** (undoing changes and isolated copies), **gh**, the GitHub tool, with `gh auth login` done once (cloning and PRs), **Node.js** (installing Codex or Gemini CLI and the ACP adapters) and the Windows **OpenSSH client**, which comes already installed (SSH computers).

### Install, uninstall and open

Ctrl+IA is portable: it does not install anything or touch the Windows registry, and everything it saves is in the data folder, next to the program. Extract the ZIP into any folder you like and open CtrlIA.exe (if SmartScreen appears, choose “More info” and “Run anyway”). To uninstall it, delete its folder; first copy the data folder if you want to keep your sessions (whatever you changed in the agents' settings stays in their own folders).

- While it starts, it says “Starting Ctrl+IA” (you can turn this off in Preferences, General). If it doesn't find any agent, it tells you to install one from Tools, “Installed agents”.
- Only one Ctrl+IA can be open per program folder: if you open it again, the window you already had comes back to the front, even if it was in the tray.
- If you open CtrlIA.exe with a folder (for example, from a shortcut), “New session” opens with that folder, even if Ctrl+IA was already open.
- The window remembers its position, its size and whether it was maximized.
- **Language:** Ctrl+IA is fully available in Spanish and English, including the guide and the key list. By default it follows the language of your Windows: English if Windows is in English, and Spanish with any other language. To choose it yourself, go to Preferences, General, “Interface language”, and restart Ctrl+IA (see “General”).
- **Don't put it in OneDrive** or in any other folder that syncs with the cloud (Dropbox, Google Drive...). Those programs lock files while they upload them and can make them read-only: updates are left half done and Ctrl+IA can stop working. Be careful: on many computers, Documents and Desktop are inside OneDrive. If Ctrl+IA opens from one of those folders, it warns you once. To move it, close it and move its whole folder, including data, somewhere else, for example C:\CtrlIA.

### Update

Ctrl+IA checks for new versions once a day (the first time, one minute after it opens) in two places: its server and GitHub. If one doesn't respond, it uses the other, and it offers you the most recent version it finds. You can turn this off in Preferences, General, and check whenever you want with Help, “Check for updates...”. If there is one, a dialog tells you your version, the new one and, if they have been published, its “What's new” notes (Alt+W), with three buttons:

- “Update now” (Alt+U): downloads it and checks that it is signed by the author and that the file is intact. The progress can be read in “Status” (Alt+S) and is spoken. During the download, “Later” becomes “Cancel” (what has been downloaded is kept); if it fails, “Retry” (Alt+R) continues where it left off, even from the other source. You need about four times the size of the package in free space.
- “Skip this version” (Alt+V): the automatic check won't tell you about it again; the manual check will.
- “Later” (Alt+L or Escape).

When the download finishes, Ctrl+IA asks you only once whether you want to **restart to apply the update** and, if there are sessions with the agent working, how many will be stopped (their conversations are kept). With “Restart now” (Enter), Ctrl+IA closes with no more questions, installs the update and opens again by itself, saying “Ctrl+IA has been updated to version...”. With “Later” (Escape), nothing is installed: whenever you want, Help, “Check for updates...” and “Update now” use what was already downloaded. If the new version doesn't start, it goes back to the previous one by itself and stops offering it to you.

The update replaces the program files (including the sample skills), never your data (settings, sessions, logs, your skills). If you prefer to update by hand, download the new ZIP from GitHub and extract it over the program folder. After updating, Ctrl+IA shows you what's new once.

### The first few minutes

1. **Check the agents:** Tools, “Installed agents...” (see “Installed agents”). If one is missing, “Install” (Alt+I); if it isn't signed in, “Sign in” (Alt+S).
2. **Create a session:** Ctrl+N. Choose the agent (Alt+A) and your project folder (Alt+W, or “Browse”, Alt+B), type a first message if you want (Alt+F) and press “Create session” (Alt+S).
3. **Type and send:** in the reply box (Alt+3), Enter starts a new line and Ctrl+Enter sends.
4. **Read the reply:** Ctrl+IA reads it when it arrives. Alt+2 goes to the message list; Enter opens the message in the viewer.
5. **Answer a permission request:** when the agent needs you, an alert sounds and Ctrl+IA tells you. Press Ctrl+Shift+A, read the “Details” and choose a button. Pressing Enter without moving always chooses the harmless option.

If you don't know what a control does, press Ctrl+H on it.

## The main window

### Areas and moving around

The window has no buttons: everything is in the menus, the context menus and shortcuts. It has three areas, from top to bottom:

- **Sessions** (Alt+1): your conversations. Its name says how many there are and the view, for example “Sessions (12, view: All)”.
- **Messages** (Alt+2): what has been said in the open session.
- **Reply** (Alt+3): the box where you type.

If you turn it on, the **reading pane** (Alt+5) is between the messages and the reply. F6 and Shift+F6 move through the visible areas. Escape, from the messages, the pane or the reply, goes back to the session list (Backspace in the messages does the same). Alt+6 goes back to the viewer of the last message you opened.

### Status bar and title

Alt+4 reads the first three parts of the status bar: the session and its status (while it works, what it is doing; if it is waiting for you, “Needs you (Control+Shift+A)”; with no session, “No session open”), the agent and the model (or how many attachments you have ready) and the context used. The fourth part shows the last alert, so you can read it with your screen reader's status bar command (Insert+End in NVDA). The window title says the session and its agent.

With “Fun words in the status bar while the agent writes” (Preferences, Announcements), while the agent writes, the bar says things like “Claude: Pondering…”, which change every few seconds. It is just for fun: they are never spoken, and Alt+4 still says “is typing”.

### Window layout

View, “Window layout”, changes what you see, without changing what the screen reader says:

- “Show the session list” (F7): hide it so the conversation takes up the whole window; Alt+1 or Escape show it again.
- “Reading pane” (F8): below the messages, the selected message in full, as in an email program. Its name says which one it is (“Reading: message 12 of 40, Claude”). You move through it with the arrow keys, copy it with Ctrl+C, and it updates without moving your cursor if the agent keeps writing.
- “Balanced layout”, “More space for the messages” and “More space for the reply box”.
- The divider: a strip between the messages and the reply that you drag with the mouse (double-clicking puts it back in place). With the keyboard, “A little more space for the messages” (Ctrl+Alt+Shift+Down Arrow) and “… for the reply” (Ctrl+Alt+Shift+Up Arrow) move it in steps of 5 and say how much the reply takes up. It never receives the focus. Choosing one of the three layouts puts it back in place.
- “Highlight the focused area”: the title of the area you are in is shown in bold and with selection colors.

Everything is remembered and is also in Preferences, Window.

### The menus

Alt or F10 takes you to the menu bar. Each command says its shortcut.

- **File:** new session, new session in the Claude app (Ctrl+Alt+D), continue here, new session from the message, fork or retry from a message, clone from GitHub, export the session or several, import and delete the imported ones, open the folder in File Explorer (Ctrl+Shift+E), in Antigravity IDE (Ctrl+Shift+G; if you don't have it, its app) or in the code editor, open in the agent's app (Ctrl+O) and exit.
- **Session:** send, send now, add to the turn, stop, reply to the agent, background activity, ask aside, compact the conversation, commands, attach, templates, send the reply to another session, the automatic conversation between sessions, quote, undo and redo file changes, session options and permissions, turn status, usage and limits, properties, “PR and checks”, agent tools, MCP servers, follow on claude.ai (remote control) and what the agent knows about you.
- **View:** go to each area, read the status bar, layout, message view, session list views (“Show”), “Sort by”, columns, filter or search, search all sessions, read the whole conversation, go to the previous or next reply, read or copy the last reply, load messages, favorites, session lists, agent tasks, copy the last code block, show tools, refresh, repeat the last notice, notice history and mute speech.
- **Organize:** rename, favorite, hide and unhide, delete, mark as finished, read or unread, groups.
- **Tools:** installed agents, agent settings, Antigravity rules, custom ACP agents, skill manager, SSH computers, usage limits, session report, backups, preferences, keyboard shortcuts (your own keys), sounds, sounds on (F9), data and log folders, and diagnostic package.
- **Help:** user guide (F1), keyboard shortcut list (Ctrl+F1), find an action (Ctrl+Shift+F10), what's new in this version, help for the control (Ctrl+H), report a bug, check for updates, “Buy me a coffee if you like my work” (opens the author's donations page) and “About Ctrl+IA” (version, author, which build it is, Python and wxPython versions, system and data folder, in a text you can copy).

**Which session each command applies to.** The organize, export, open and properties commands act on the selected session if you are in the session list, and on the open one in the other areas. Usage, session permissions and what the agent knows about you use the open session or, if there is none, the selected one. Send, stop, session options, commands, quote, forward, turn status and agent tools need an open session.

Session options and permissions, agent tools, undoing changes, adding to the turn, resending and the conversation between sessions only work in sessions created in Ctrl+IA; with the others, first use “Continue here”.

In all lists, including those in dialogs, the Applications key (or Shift+F10) opens the item's context menu; in text boxes, it opens the edit menu. In dialogs, Enter presses the default button and Escape is the same as “Cancel” or “Close” (with a drop-down list open, it only closes the list); in dialogs that have “OK”, nothing is saved until you press it, and in questions about deleting or removing, “No” is the default. Long texts (About, agent tools, the PR) open in a dialog with “Copy to clipboard” (Alt+C) and “Close” (Alt+L or Escape).

“About” also says which build your copy is, for example “Build: commit 1a2b3c4 on main, 2026-11-29”. If you are asked for that information for a bug, copy it from there; the report from “Report a bug” already includes it.

### Your keyboard shortcuts

In Tools, “Keyboard shortcuts...”, you can change the key of any action in the menus. For each action, the list says its name, its key (or “No key”), whether you changed it or it is the default, and which menu it is in. “Filter” keeps only the ones that contain what you type, in the name, the key or the menu.

- **Enter** (or “Change key...”) opens “Change key”. Press the combination you want there: Ctrl+IA says it right away and explains what would happen: “No one has it”, “Export the session has it; if you assign it, it will be taken from it” or why it can't be used. Enter or “Assign” give it; “Try another” clears it so you can press another one; Escape or “Cancel” change nothing. In that dialog, Tab, Escape, Enter, Alt+F4, Ctrl+H and Alt with a letter do what they always do.
- **Delete** (or “Remove key”) leaves the action without a key; it is still in its menu and in “Find an action”.
- **“Reset”** gives the action back its default key, and **“Reset all...”** does it for all of them (it asks first).

Changes are saved and take effect right away, without restarting: the menu already shows the new key. If you give an action the key of another one, the other one is left without a key and you are told.

Not all keys can be used. Ctrl+IA doesn't let you choose:

- The ones the program always uses: Enter, Ctrl+Enter, Ctrl+Shift+Enter, Ctrl+Alt+Enter, Delete, Shift+Delete, Ctrl+C, Ctrl+H, F6, Shift+F6, F10, Shift+F10, Alt+F4, Escape, Tab and Ctrl+0 to Ctrl+9 (they read columns in lists). That is why “Send”, “Send now”, “Add to the running turn” and “Help for the focused control” aren't in the list.
- Insert and Caps Lock, which belong to your screen reader.
- The arrow keys, Home, End, Page Up and Page Down, alone or with Ctrl, Alt or Shift, Space and Backspace.
- A single key, except F1 to F24; Shift with a letter or a number; Alt with a letter, a number or a symbol (they open the menus and press the buttons).
- Ctrl+X, Ctrl+V, Ctrl+A, Ctrl+Z and Ctrl+Y, which edit text.
- A Ctrl+Alt combination that types a character with your keyboard (AltGr): on a Spanish keyboard, for example, Ctrl+Alt+E types €, Ctrl+Alt+2 the at sign and Ctrl+Alt+3 the number sign. Ctrl+IA checks this with the keyboard layout you have set.
- The keys of the submenus (F7, F8, Alt+5, Ctrl+Alt+B, Ctrl+Alt+P, Ctrl+Alt+Shift+Up Arrow and Down Arrow), which can't be changed.

Your keys are saved in `data/config/teclas.json`, inside the data folder, and travel with it. If that file gets damaged, Ctrl+IA sets it aside (renames it to `teclas.json.roto-` with the date), goes back to the default keys and tells you. The key list (Ctrl+F1) then starts with “Your changed shortcuts”, with each change and the default key it replaces; the rest of the list shows the default ones.

### Find an action

Help, “Find an action...” (Ctrl+Shift+F10) finds any action in the program by its name, including those in submenus, without going through the menus.

1. In “Search”, type words from the name, in any order and ignoring accents and capitalization: “export several”, “sessions group”. Its key also works (“ctrl+/”, “ctrl+shift+n”), or something from its description. When you stop typing, Ctrl+IA says how many actions there are.
2. Down Arrow takes you to the results list. Each row says the name, the key (yours, if you changed it) and the menu. The ones you use often come first. If you type a letter while in the list, you go back to the box with it; Backspace goes back and deletes the last one, and Up Arrow on the first row also goes back.
3. Enter performs the chosen action, after closing the dialog. In the “Search” box, Enter performs the first one in the list.

Actions that can be checked (such as “Show tools”) say whether they are checked now.

### Tray and exiting

With “Minimize to the system tray” (Preferences, General), when you minimize, an icon stays next to the clock and the agents keep working; Ctrl+IA says “Ctrl+IA is still in the system tray.”. To come back: Windows+B, go to the icon and press Enter (or click it); its menu has “Show the window” and “Exit”.

If the reply box has something typed but not sent, when you exit Ctrl+IA warns you that it would be lost and asks you (you can turn this off in Preferences, General). If there are agents working, when you exit Ctrl+IA tells you how many will be stopped and asks you. If there are none, closing the window (Alt+F4) asks “Do you want to exit Ctrl+IA?” if you have “Confirm before exiting” on (Preferences, General); File, “Exit” and “Exit” in the tray don't ask.

If you shut down or restart Windows (or sign out) with Ctrl+IA open, it closes by itself in an orderly way, without asking anything: it stops the agents, saves the settings and doesn't prevent the computer from shutting down.

## The session list

A **session** is a conversation with an agent in a working folder; the agent remembers everything that was said even if you come back another day. The list shows the sessions created in Ctrl+IA and also those from other programs (the terminal, the Claude app, Codex, Antigravity, Ollama) on this computer and on your SSH computers. Those can only be read: to continue them, use “Continue here”.

### Columns

As you move up and down, the screen reader reads the visible columns in their order. With Right Arrow and Left Arrow you hear them one by one, Ctrl+1 to Ctrl+9 and Ctrl+0 read that column, and Ctrl+Shift+Home and Ctrl+Shift+End read the first and the last one (this works in all Ctrl+IA lists, except in the session lists, where Ctrl+1 to Ctrl+0 change pages).

- **Title** (“Favorite:” before it if it is one), **Status** (with “new reply” if there is an unread reply), **Agent**, **Folder** and **Last activity** (“5 minutes ago” or the full date, depending on Preferences): the default ones.
- Also: **Source** (Ctrl+IA, Terminal, Claude app, Cowork, Codex, Antigravity app, Antigravity CLI, Ollama app, Other, “Imported from” a computer or “… on Studio Mac (SSH)”), **Unread**, **Groups**, **Last message** (without formatting marks; a code block is read as “Code block”), **Created**, **Model** and **Computer** (“This computer (Windows)” or the SSH computer).

View, “List columns...”: in “Visible columns” (Alt+V), Space checks or unchecks, and Alt+Up Arrow or Alt+Down Arrow (or “Move up”, Alt+U, and “Move down”, Alt+D) change the order. “Reset” (Alt+R) checks them all. At least one must remain. Preferences, List reading, offers the same columns except Computer, which can only be added from here.

### Statuses

“Inactive”, “Working”, “Needs you” (waiting for your answer to a permission request, a question or a plan), “Working in the background” (it replied, but it is still doing something behind the scenes), “Error” (the last turn failed), “Closed”, “Finished” (you marked it as finished) and, rarely, “Unknown status”.

### Views, sorting and filter

View, “Show”, chooses which sessions appear; Ctrl+IA remembers the view and says how many there are:

- “All”; “Needs you or working”, “Needs you”, “Working” and “With unread replies” (without the finished ones).
- “Created in Ctrl+IA”, “Favorites” and “No group”.
- “Only Claude”, “Only Codex”, “Only Antigravity” and “Only Gemini” (Ollama and the other ACP agents have no view of their own).
- “Opened in the terminal” and “From the Claude app (desktop and Cowork)”.
- “Imported from another computer”, “Only from this computer (Windows)” and “From other computers over SSH”.
- “Finished”, “Hidden” and “Archived” (the ones you archived in the Claude app). Hidden and archived sessions only appear in their own view, unless you change this in Preferences, History.
- “Group: …”, one per group.

View, “Sort by”: “Most recent first” (the default), “Oldest first”, “By status (the ones that need you first)”, “By title”, “By folder” and “By agent”.

**Filter by category:** View, “Filter sessions by category” (Ctrl+Alt+Shift+V) combines several things at once. It has a checkbox list per category: “Agent” (Alt+A), “Status” (Alt+S: needs you, working, idle, finished), “Origin” (Alt+O: created in Ctrl+IA, terminal, Claude app, Codex, imported...), “Computer” (Alt+U) and “Group” (Alt+G, with “No group”). In each list, Space checks or unchecks, Ctrl+A checks all and Ctrl+Shift+A none. A session is shown if it matches some checked box in every list. “Result” (Alt+R) says how many would be shown and updates as you check; “Show all again” (Alt+W) checks everything; “Filter” (Alt+F) applies it. It adds to the “Show” view and to the text filter, it's remembered when you close, and the list's name says what is left out, for example “categories: Agent: without Codex”. New things (an agent or a group that appears later) come checked.

**Filter:** in the list, press Ctrl+F, type and press Enter. Only the sessions whose title, folder, last message, agent, groups or computer contain all the words remain, ignoring capitalization and accents. Escape in the list, or emptying the box, removes the filter; it is not saved when you close.

### How it updates

Ctrl+IA rereads the sessions every few seconds (those on SSH computers, every half minute). While you move through the list, the rows don't change place: they are updated where they are and new ones go to the end. F5 re-sorts the list, rereads the SSH computers right away and says how many sessions are visible, how many need you and how many are working; with a view, categories or a text filter, it says which ones and how many of all are visible (“Showing Claude only, containing “web”: 3 of 40”).

### Opening a session and new replies

Enter opens the session: Ctrl+IA says how many messages it has and leaves the focus on the last one (skipping the automatic “Allowed…” notices at the end). Its unread replies are marked as read. With “Open the last session at startup” (Preferences, General, on by default), the one you had when you exited opens, if it is in the chosen view.

A session has a “new reply” when the agent answered after the last time you opened it in Ctrl+IA, even if it is from another program (Ctrl+IA doesn't know whether you already read it there; the first time it sees another program's session, it marks it as read). Ctrl+Q marks it as read or, if it had nothing new, as unread; Ctrl+Shift+Q marks all as read. This mark only exists in Ctrl+IA (imported sessions don't have it).

### A session's context menu

Depending on the case: “Open”, “Continue here” (in sessions from other programs and imported ones), “Open in the agent's app”, “Open in the Claude app with options” (in Claude Code sessions on this computer), open the folder in Antigravity IDE or in File Explorer, “Rename”, favorite, “Mark as finished” or “Reactivate”, read or unread, add to, remove from or move between groups, hide or unhide, “Delete permanently” (in imported sessions, “Delete the imported copy”), “Export”, “Copy title” (Ctrl+C), “Properties” and, in sessions on this computer with a folder, “PR and checks”.

## Creating and continuing sessions

### New session

Ctrl+N. The fields, in order:

- “Agent” (Alt+A). Agents that aren't installed say “(not installed)”. The one you choose becomes the default.
- “Computer” (Alt+U): only if you have SSH computers.
- “Working folder” (Alt+W): type it or choose a recent one with the arrow keys (it suggests the last one, the group's folder if you create the session from a group, or the one in Preferences if there is none). “Browse...” (Alt+B). With a “Projects base folder” (Preferences, General), the project name or a path that doesn't start with the drive is enough. “~\projects\web” (your personal folder) and a path pasted in quotation marks also work. If the folder doesn't exist, Ctrl+IA asks whether to create it.
- “Work in an isolated copy (separate git branch)” (Alt+K) and “Branch name” (Alt+N): see the next section.
- “Group” (Alt+G) and “Title (optional)” (Alt+T). Without a title, the beginning of the first message or the folder name is used.
- “Model” (Alt+M): “… default” lets the agent decide. Ctrl+H tells you what the chosen model is for and which effort levels it supports; Help, “About the agents' models”, explains them all. Claude Code, Codex, Antigravity and Ollama bring their real list, which arrives by itself; ACP agents, the one they announce when you chat. With Claude Code, each name says which version is behind it right now, for example “Opus (most capable), now Opus 5.5”.
- “Effort” (Alt+E): how much it thinks before answering; more effort means more careful answers, but slower and with more usage. With Claude Code and Codex only the levels the chosen model supports are listed (Haiku 4.5, for example, has no effort) and, if you change the model, the one you had is kept if the new model supports it. The same goes for “Session options”.
- “Permission mode” (Alt+P): what it can do without asking you (Ctrl+H explains the chosen one). It suggests the initial mode from the agent's settings for that folder (see “Agent settings”), and it changes with the folder unless you chose it by hand.
- “Run as a Claude Code agent”, only with Claude Code on this computer (no access key: reach it with Tab): the whole session is one of Claude Code's agents, yours, your plugins' or its own, such as Explore. It works with that agent's instructions and tools and, if the agent has its own model, with that model (Ctrl+H says so). “None” is Claude Code as usual. The list arrives by itself when the dialog opens.
- “Also use it from your phone or claude.ai (Remote Control)”, only with Claude Code on this computer (no access key: reach it with Tab): Ctrl+IA starts Claude Code as soon as the session is created, even if you don't write anything, turns Remote Control on and tells you its claude.ai address; from then on you can follow and continue it from the Claude mobile app or claude.ai, with your account. It stays online for the time set in Preferences, Agents (3 hours after each answer by default; see “Following the session from your phone or the web”). It's remembered for next time.
- “Response style” (Alt+L), only with Claude Code: “Concise” (short and direct, comfortable to listen to), “Proactive”, “Explanatory”, “Learning” or your own.
- “Skill category” (Alt+C), “Skills from the catalog for the session” (Alt+O) and “View and manage the skill catalog...” (Alt+V): see “Skills”.
- “Session instructions” (Alt+I) and “Additional working folders” (Alt+D), with Claude Code and Codex: what the agent must keep in mind throughout the session, in addition to your instruction files (8,000 characters at most), and other folders where it can work. In the folder list, Insert adds one and Delete removes the selected one; a whole drive or the root of a shared folder is never allowed. With Codex, the folders only apply in the modes that write to the project folder.
- “First message (optional)” (Alt+F; Enter is a new line) and “Create session” (Alt+S).

A drop-down list with only one option appears disabled, and its access key does nothing (it used to take you to the next field). Over SSH, the arrow keys in “Folder” offer the folders already used on that computer.

For each agent, Ctrl+IA remembers the model, the effort and the style you chose last time, here or in “Session options”. If something is missing (the folder doesn't exist, the agent isn't installed), it tells you and takes you to the field. With a first message, it is sent and you go to the messages; without one, you go to the reply box.

### New session in the Claude app

File, “New session in the Claude app” (Ctrl+Alt+D) sets up a session of the Claude desktop app from here and opens it there. It needs the Claude app installed. The fields, in order:

- “Working folder” (Alt+W), with “Browse...” (Alt+B): the arrows offer your recent folders and the ones that already have Claude conversations. The folder of the session selected in the list is suggested.
- “Conversation” (Alt+O): if the folder already has Claude conversations (from the app, the terminal or Ctrl+IA), continuing the most recent one is suggested, and the app opens it with everything Claude remembers of it. Each one says its title, where it comes from and when it was used. “Start a new conversation” starts from scratch in that folder.
- “How to start it” (Alt+S), only for a new conversation. The Claude app doesn't let another program set the model or the permissions of a new session, so there are two ways:
  - “In the app”: the app opens the session with the folder already chosen and your first message typed in its box, without sending it. You choose the model, effort and permissions in the app.
  - “With Ctrl+IA”: Ctrl+IA starts the session here with the “Model” (Alt+M), “Effort” (Alt+F) and “Permission mode” (Alt+P) you choose, sends the first message and, when Claude answers, stops keeping it open and opens it in the app. The app keeps its model and permission mode (except “Bypass permissions”, which the app turns into “Accept edits”); the effort goes back to the app's own. It needs a first message. If the first message doesn't finish well, it isn't opened in the app: Ctrl+IA tells you and you open it with Ctrl+O whenever you like.
- “Also use it from your phone or claude.ai (Remote Control)” (Alt+U), only with “With Ctrl+IA”: Ctrl+IA turns Remote Control on when it starts the session and the Claude app keeps it when it receives it, so you can follow and continue it from the mobile app or claude.ai. With “In the app” it isn't possible: the app doesn't let another program turn it on, so do it in the app itself.
- “First message” (Alt+G; Enter is a new line).
- “Claude window” (Alt+N): “The main window” or “A new window”. The Claude app only opens a new window blank: you choose the folder and everything else there, which is why the other fields are disabled. With the main window, whatever that window had stays in the app's session list.
- “Virtual desktop” (Alt+V), only if you have more than one Windows virtual desktop: which one you want Claude's window on. Ctrl+IA moves it there as soon as the app opens it. “Go to that desktop” (Alt+T) also switches to that desktop; if you leave it unchecked, you stay on yours and the window waits for you there. If Ctrl+IA can't find the window or Windows doesn't allow moving it, it tells you and the window stays where the app opened it.
- “Open in Claude” (Alt+A).

Ctrl+IA remembers what you chose last time. If you choose a Ctrl+IA conversation, it first stops keeping it open, as with Ctrl+O.

**From the session list:** on a Claude Code session on this computer (from the app, the terminal or Ctrl+IA), File or the context menu, “Open in the Claude app with options” (Ctrl+Alt+Shift+O), opens this same dialog with its folder and that conversation already chosen: you only have to choose the virtual desktop (and, if you like, another conversation of the folder or a new one). Existing conversations always open in Claude's main window, because the app only opens new windows blank.

### Isolated copy on a new branch

With “Work in an isolated copy”, Ctrl+IA creates a second copy of your git repository with its own branch (it suggests “ctrlia/date-time”; it accepts unaccented letters, numbers, periods, hyphens, underscores and slashes) inside your project, in .ctrlia\worktrees, and the agent works there without touching your usual copy. It is useful for large changes or for having two agents in the same project. Ctrl+IA doesn't merge the changes into your branch: do it yourself or ask the agent. It needs Git, and the folder must be a repository.

In “How to start the copy” (Alt+H) you choose whether the new branch starts from what the folder has (as before), from the latest version of origin's main branch (Ctrl+IA fetches it first; it may take a moment and it tells you; the new branch doesn't track the main branch, so a push doesn't go to it) or whether you want to use a branch that already exists. In that case, “Branch that already exists” (Alt+Y) shows your branches, those from origin (they say “on origin”) and, at the end, the ones that are already in another copy and where: git doesn't allow using the same branch in two copies.

### Clone a GitHub repository

File, “Clone a GitHub repository...”. Ctrl+IA asks gh for your repositories and those of your organizations and shows them in “Repositories” (Alt+R), with owner, description and visibility; the focus starts in the list, “Filter” (Alt+F) narrows it and Down Arrow goes back to it. The last row, always present, is “Another repository: type owner/name by hand...”. Choose the folder: the copy is created inside it, with the repository's name, and then “New session” opens with it. If you don't have gh or haven't signed in to it, it tells you what to do. Ctrl+IA doesn't save your credentials.

### New session from a message

To explore something separately without sidetracking the conversation: in the message list, the viewer or the reading pane, press Ctrl+Alt+N (also in File and in the message's context menu). “New session” opens with the same agent, the same folder (or computer) and the message, or the part of it you selected, quoted as the first message; type your question below it. The new session only knows what was quoted; for it to remember the whole conversation, use “Continue here”.

### Fork or retry from a message

With Claude Code and Codex, to go back to a point in the conversation without touching the original:

- **Fork from here** (File, “Fork from the message...”, or the message's context menu): creates a new session that remembers the conversation up to and including the chosen message, and nothing that came after it. It is useful for trying another path from a specific reply.
- **Retry from here** (File, “Retry from your message...”, or the context menu of one of your messages): the new session remembers the conversation up to just before that message of yours, and the message goes back to the reply box so you can change it and send it again.

Ctrl+IA asks first, and the new session comes with the messages up to that point copied, so you can read all of it. The original stays the same. This also works with Claude Code and Codex sessions from other programs. If the message doesn't have the mark the agent needs (messages from before version 1.6.0, or one that didn't reach the agent), it tells you. The files in the folder don't change: to restore them, use “Undo file changes from the message” (Ctrl+Alt+Z).

### Continue here

Ctrl+Shift+N creates a new session in Ctrl+IA that continues another one: the agent remembers the whole conversation and the new session comes with the original's messages so you can read them. It is useful for continuing a session from another program here, or for trying another path without losing the original. Confirm the title (it suggests the same one with “(continued)”) and press Enter.

- It works with Claude Code, Codex and Ollama (including the chats in its app). It keeps the model, the effort and the mode; sessions from other programs start in the initial mode from the agent's settings.
- If the original is from Ctrl+IA, the continuation doesn't copy its messages (they stay in the original), although Claude Code, Codex and Ollama remember it. With Antigravity, Gemini and ACP agents, continuing a Ctrl+IA session starts a new conversation that remembers nothing.
- With Antigravity CLI sessions, no copy is made: the Ctrl+IA session continues the same conversation. Sessions from the Antigravity app can't be continued: Ctrl+O opens them in the app.
- With “When continuing another program's session, keep using the original instead of copying it” (Preferences, History), Claude Code and Codex sessions aren't copied either: what you say here later appears in the terminal, the app or your Mac. For safety, this only happens if the original isn't open in another program and hasn't been used in the last two minutes; otherwise, it offers you a copy. First close the session in the terminal or in the app, and don't use it in both places at once: the conversations would get mixed up.
- The original folder must exist and the session must have at least one message. If it works on another computer over SSH, the continuation stays there.
- If Claude Code already deleted the original, the session is a kept copy: it is continued like an imported one (see “Continue an imported session”).

### Continue an imported session

This also applies to sessions restored from a backup and to kept chats whose original no longer exists. With a session imported from another computer, Ctrl+Shift+N (or typing in its box and accepting) opens “New session” with the same agent if it is on this computer, the original folder if it exists here, and the title “(continued)”. The new session comes with its messages, and your first message reaches the agent with the previous conversation in front of it (only what you and the agent said; trimmed if it is very long, keeping the beginning and the most recent part, and the agent is told). The imported session doesn't change.

## Chatting

### Sending, the queue and stopping

- **Send:** Ctrl+Enter from the reply box. Enter and Shift+Enter start a new line. Ctrl+IA says “Sent” and plays a sound (with “Read my own messages when sending them”, Preferences, Announcements, it repeats what you sent). What you typed and the attachments stay in the box even if you switch sessions. With no session open, it offers to create one with your text; in a session from another program, to continue it here; in an imported one, to continue it in a new session.
- **The queue:** if you send while the agent is working, the message waits and goes out when it finishes (“Message queued: it will be sent when the agent finishes”). You can leave several (with Codex, up to 20). If you change your mind about one, go to it in the message list and press **Delete** (or “Remove from the queue” in its context menu): it isn't sent and goes back to the reply box. If it had already reached the agent, Ctrl+IA tells you and leaves it alone.
- **Send now** (Ctrl+Shift+Enter): interrupts the agent and passes your message to it right then (“stop, that's not the file”). If it isn't working, it is a normal send. With attachments it can't interrupt: the message is queued.
- **Add to the running turn** (Ctrl+Alt+Enter), with Claude Code and Codex: adds a detail to what the agent is doing, without stopping it (“also update the README”); it takes it into account in the same turn. No attachments. With other agents, or if it isn't working, it tells you what to use and your text stays in the box. It tells you when the agent has it: “Claude picked up your message” or “Codex received your message”. If Claude had already finished when it arrived, it tells you that it is now replying to your message.
- **Stop** (Ctrl+.): stops the agent. Queued messages go back to the reply box and Ctrl+IA tells you.
- **If a message doesn't reach the agent** (the turn had already ended, or it rejected it), it is never lost: it goes back to the reply box and leaves the message list, and if the session wasn't open, Ctrl+IA tells you that you'll find it there when you open it; in the meantime it stays in the list with the “Not delivered” indicator.
- **If it isn't known whether a message added to the turn arrived** (the agent closed or didn't respond), it stays in the list with the “Unconfirmed” indicator and Ctrl+IA tells you. The agent may have it, so it doesn't go back to the box and isn't resent by itself: look at what it replies and, if needed, use “Resend...” in its context menu.
- If a turn fails, your message stays in the conversation: “Resend...”, in its context menu, repeats it.
- **If a usage limit cuts off the reply**, Ctrl+IA keeps your message and resends it by itself when the limit resets, if the agent says at what time (Claude Code and Codex do). It tells you: “You've reached the usage limit. Ctrl+IA will resend your message when it resets, at 18:30. Control+Period cancels this.” and, when the time comes, “The usage limit has reset: resending your message.”. It is canceled by Ctrl+. (even if the agent is no longer working), typing and sending something else in that session, closing or archiving it, and exiting Ctrl+IA. If the agent doesn't say when it resets, Ctrl+IA tells you and doesn't resend it. If by then the session is a different conversation, it doesn't resend it either. You can turn this off in Preferences, Agents, “Resend the message when the usage limit resets”.

### Attaching files and images

- Ctrl+Shift+F chooses one or more files for the next message; if there are already attachments, it offers “Add more”, “Remove one...” (you choose which) or “Remove all”. The status bar says how many you have ready.
- You can also drag files from File Explorer and drop them on the Ctrl+IA window: they are attached to the next message and Ctrl+IA says which ones and how many there are (the same file isn't attached twice).
- Ctrl+V in the box attaches what you copied if it is an image (a screenshot, an image from the browser) or files copied in File Explorer. If what you copied also includes text (an Excel cell, a Word paragraph), Ctrl+V pastes the text and tells you; **Ctrl+Alt+V** (“Attach copied content”) attaches the image or the files anyway.
- Claude Code, Codex and ACP agents receive images and files; Antigravity receives the path and reads them itself; for Ollama, see its section; over SSH, see “What changes in a session on another computer”.

### Slash commands and templates

**Ctrl+/** (“Commands and skills”): the commands that start with a slash, such as /compact, and the agent's skills. It opens in the “Commands” list (Alt+M), where Enter chooses; to shorten it, press Alt+F and type (Down Arrow goes back to the list and Enter chooses the first one). The command is placed at the beginning of the box; if the box already started with “/”, it replaces everything you typed. Claude Code always provides them, ACP agents once you have started chatting; Codex and Antigravity don't support them from Ctrl+IA.

**Ctrl+Shift+P** (“Message templates”): your saved messages. In “Templates” (Alt+T), with title, text and uses, Enter inserts the template at the cursor in the reply box, F2 edits it and Delete deletes it. Buttons: “Use” (Alt+U), “New...” (Alt+N, which comes filled in with whatever you have typed; in its dialog, “Title”, Alt+T, and “Text”, Alt+X, where Enter is a new line and Alt+O accepts), “Edit...” (Alt+E), “Delete” (Alt+D), “Save the current text as a template” (Alt+A) and “Close” (Alt+C).

### Background activity

Agents sometimes launch subagents (another agent that does part of the work) or commands that keep working separately, such as long tests or a server. **Session, “Background activity...” (Ctrl+Alt+A)** shows them live:

- “Tasks” (Alt+T): one row for each, the ones still running first. Each row says what it is (“Subagent “count files” (general-purpose)”, “Command: npm test”), its status (running, finished, failed or stopped), how many tools it has used, its tokens, how long it has been going and what it is doing right now.
- “Details” (Alt+D): everything about the selected one: the assignment it received, each step it has taken (“Reads x.py”, “Says: ...”, “Result: ...”), its summary when it finished and the end of its output.
- The window updates by itself every second without moving you: the row you are on is only read again if it changes, and the details don't change while you read them. F5 refreshes everything. When you open it, it places you on the latest item still running.
- **Delete** stops the selected task, after asking you (with Claude Code and Codex); whatever it has done stays as it is. Ctrl+C copies its details. The Applications key opens the menu with everything. It isn't modal: you can keep working in the main window with it open. Escape or “Close” (Alt+C) close it.

When a subagent or a command starts or finishes, a sound plays and Ctrl+IA says so (“Starting: subagent...”, “Finished: ...”); the step it is taking appears in the status bar. You can turn this off in Preferences, Announcements and Sounds. With Claude Code, if a subagent asks you for permission, the title says so (“The subagent “count files” wants to run...”). Background agents keep working even if the reply has finished: Ctrl+IA no longer cuts them off after ten minutes. When you stop the turn with Ctrl+., the subagents stop too. With Claude Code, **Session, “Move what's running to the background” (Ctrl+Alt+Shift+A)** does what Ctrl+B does in its terminal: the commands and subagents the turn is waiting on keep running in the background and Claude carries on without them, without losing work.

### Ask aside

**Session, “Ask aside...” (Ctrl+Alt+S)**, with Claude Code and Codex, asks a quick question about the session that isn't added to it: “which files have you touched?”, “summarize the plan for me”. The agent answers with what it knows from the conversation up to its last finished reply, using a read-only copy that can't change anything or use MCP servers, and that isn't saved. You can ask while the agent is working in the session.

In the window, type in “Question” (Alt+Q; Enter makes a new line) and press Ctrl+Enter or “Ask” (Alt+K). The answer arrives in “Answers” (Alt+A) as it is written and is read when it finishes. The following questions carry the previous ones with their answers in front of them, so you can ask follow-up questions (“and the second one?”). Ctrl+IA remembers them for each session while it is open. This also works with sessions from other programs. If there is no finished reply yet, it tells you.

### Compact the conversation

When the context fills up, the agent summarizes the conversation (“compacts” it) and keeps working. **Session, “Compact the conversation” (Ctrl+Alt+K)** asks it to do this whenever you want, with Claude Code and Codex: it asks first, and from then on the agent remembers the summary instead of each message (the messages stay in the list so you can read them). With the agent working, wait for it to finish or stop it. Ctrl+IA tells you when it starts compacting and when it finishes, with how much context was freed.

### Session options

Ctrl+Shift+O, with a Ctrl+IA session open: “Title” (Alt+T; empty keeps the previous one), “Model” (Alt+M), “Effort” (Alt+E), “Permission mode” (Alt+P), “Response style” (Alt+R, with Claude Code) and the catalog skills: “Skill category” (Alt+C), “Session skills” (Alt+S) and “View and manage the skill catalog...” (Alt+V). With Claude Code and Codex, also “Session instructions” (Alt+I) and “Additional working folders” (Alt+D). Everything applies from the next message (with Claude Code, the model changes right away); the style and the instructions apply only to this session, without touching the agent's settings. Changing the style, the skills or the instructions in the middle of a conversation now works with Claude Code (before, it kept the ones from the beginning).

### Turn status

A turn is what the agent does from when you write to it until it finishes replying. Ctrl+Shift+T says since when it has been working and its last action (or its status and how long the last turn took, if it isn't working), the subagents and background commands still running and what they are doing, how many requests Codex has decided with its automatic review (“12 requests allowed automatically. 1 not allowed”), the messages queued or added to the turn, whether a reply from you is pending, how its task list is going and, if the branch has a PR, how its checks are going. With “Announce progress of the agent's task list” (Preferences, Announcements) and reading set to “Full”, each finished task is announced (“Done: run the tests. 4 of 7”). When a turn ends with a code review, Ctrl+IA summarizes it (“Review: 5 findings, 2 confirmed”). If your last message is waiting for a usage limit to reset, it says that too, with the time.

### Messages suggested by Claude

With “Put the next message Claude suggests in the reply box” (Preferences, Agents; it is off by default because each suggestion uses a little of your plan), when each reply finishes, Claude Code can suggest what you would say to it next. If that session's reply box is empty and you have the session open, the suggestion appears in it, fully selected, and Ctrl+IA says “Suggested message in the reply box.”. Typing replaces it, and Ctrl+Enter sends it as it is. It never replaces what you have typed, and if you switch sessions without touching it, it leaves the box.

## Replying to the agent

### When it asks you for something

The agent stops to wait for you when it needs permission (to change a file, run a command, use an external tool), asks you a question or proposes a plan. The permission sound plays, Ctrl+IA says, for example, “Codex needs you in “Web”… Press Control+Shift+A to answer”, the session changes to “Needs you” and, if you are in another program, a Windows notification appears. The agent waits as long as needed: Ctrl+IA never answers by itself.

**Questions written in the reply.** Sometimes the agent ends its reply by asking you something (“Which database do you prefer?”) instead of using its question tool, and the session used to stay as if it weren't waiting for anything. Now Ctrl+IA treats it as just another question: a sound plays, the session changes to “Needs you” and Ctrl+Shift+A opens the question in the usual dialog, with “Answer” or “Don't answer”. What you answer reaches the agent as your next message. If the agent proposes options, they appear as options you choose with the arrow keys: both the ones it writes in a numbered or bulleted list after the question, and the ones it gives just before asking you “Which one do you prefer?”, or those in a “questions” block (the same format as its tool). If it asks several questions in a row in a list (“1. Which database? 2. With sign-in?”), they all appear, each with its options, and you answer them at the same time. A question with no options is answered by typing in its field. Offers to keep working (“Do you want me to run the tests?”, “Anything else?”) don't count, unless they present two paths (“should I do it with A or with B?”). If you type something else instead of answering, the question is withdrawn by itself. You can turn this off in Preferences, Agents.

**Ctrl+IA's Windows notifications** take you to the session that is alerting you: click it and Ctrl+IA comes back to the front with that session open and, if a reply from you is pending, reminds you of Ctrl+Shift+A.

### The reply dialog

Ctrl+Shift+A opens the request of the open session or, if it has none, that of another session. The title says what the agent wants.

- “What the agent wrote before” (Alt+W): if it wrote something just before (a draft, a commit message); the focus starts here.
- “Details” (Alt+D): everything it wants to do (command, folder, reason, changes). If the previous field doesn't exist, the focus starts here.
- The fields of the question, if it is one.
- “Message for the agent (optional)” (Alt+M) or “What to change in the plan (optional)” (Alt+C): the agent receives it if you deny or keep planning.
- One button per answer, with its letter (Ctrl+H explains each one), and “Answer later”.

**Enter always presses the harmless option** (deny, don't answer or keep planning): an extra Enter never authorizes anything. Escape or “Answer later” close without answering and the agent keeps waiting; come back with Ctrl+Shift+A. If you stop the agent or the turn ends, the request is withdrawn by itself. When you answer, Ctrl+IA says what you chose and how many requests are left.

### Permissions, questions and plans

- **Permissions:** “Allow once”, “Allow for this session” (it doesn't ask the same thing again in this session; Ctrl+IA saves it), “Always allow” or “Always allow in this folder” (the agent itself saves it), “Deny”, “Always deny” and “Deny and stop the turn”. Each agent offers its own (see its section).
- **Questions:** each one with its heading: a list if you choose one answer, check boxes if you choose several, or a field to type in (Enter in it sends your answer); if the agent supports it, the last option is “Another answer (type it below)”, and just typing in the field below selects it (Enter in that field also sends). A read-only field shows the chosen option in full and, if Claude includes a preview with it (a draft, code), that too. Press Tab to go to “Answer” (Enter in the list presses “Don't answer”); if you missed a question, Ctrl+IA takes you to it.
- **Plans:** in the planning modes, the whole plan is in “Details”. With Claude Code: “Approve and accept edits”, “Approve and ask for each change”, “Approve without starting yet” (the plan is fine, but Claude stays in “Plan only” and doesn't change anything until you ask it to; useful if you only wanted the plan or an issue) or “Keep planning” (first type what to change in “What to change in the plan”). Enter is still “Keep planning”.

If the agent asks for the same thing several times at once, Ctrl+IA only alerts you about the first one; if you allow it for the session or always, the others are allowed with your answer.

**Requests from external tools:** a tool (MCP server) can ask you for information (one field per item; secrets aren't shown), to open a link (open it yourself and press “OK”) or to confirm something: “OK”, “Decline” or “Cancel”. If it asks for something Ctrl+IA can't fill in, it only offers “Decline” or “Cancel”.

### Session permissions

Ctrl+Shift+M shows what the agent can do without asking you in the session:

- “Permission mode for “session”” (Alt+P), explained; “Change the mode...” (Alt+M) opens “Session options”. “When it applies” explains when the changes take effect.
- “Allowed in this session” (Alt+A): each rule with its explanation and its date (“Run “git push” with any arguments… Allowed on 17/10/2026”), and with Claude Code, the folders that were saved with the permission. “Remove” (Alt+R or Delete) and “Remove all” (Alt+L), after asking you.
- “Rules in …'s settings” (Alt+S), read only: with Claude Code, what its own settings allow, ask about or forbid in that folder, with the file of each rule (including the ones from “Always allow in this folder”, and whether any is waiting for the folder to be trusted); with Codex, its saved rules, one per line and with their file: “Allowed without asking”, “Always asks” or “Never allowed”, the commands that start with those words. Ctrl+IA reads them without running anything; if a file can't be read, it tells you. They are changed in “Agent settings” or in the agent (over SSH they aren't read).
- “Automatic review decisions” (Alt+D), read only and only if the Codex session has used it: what Codex has allowed or denied by itself, with the date, the action, the risk and the reason it gave, the most recent first.

What you remove applies from the next message (with Codex, from the next request). Session rules are only saved by Ctrl+IA, and a continuation starts with none. “Close” (Alt+C).

## Reading messages

### The message list

Each row is a message, from oldest to newest, with these columns:

- **Who:** “You”, the agent, “Tool” (an action, such as reading or editing), “Notice”, “Error”, “Change” (a modified file), “Plan” or “Reasoning”.
- **Message:** the full text (it's read in full even if you can't see all of it).
- **Time:** the time if it's from today; otherwise, the date.
- **Indicators:** what it contains, for example “Question awaiting answer, 2 code blocks, 3 links”. Also “Permission granted”, “Plan approved”, “Failed”, “Stopped”, attachments, changed files, “Unconfirmed”, “Not delivered”, “Long” and “Favorite” with its note. You can remove each indicator in Preferences, List reading.

You can add the “Number” column in Preferences, List reading. Home goes to the first message and End to the last. New messages are added at the end without moving your focus, even if you left it on the last one: when you come back with Alt+2, you keep moving down from where you were. Ctrl+T (or Preferences, Messages) shows or hides the agent's actions (“Tool”, with its result in the details). Reasoning is only shown with “Save and show reasoning” (Preferences, Messages) and with actions shown.

**List views.** View, “Message view” chooses what you see: “Everything”, “The conversation (you and the agent)”, “Only the agent's replies”, “Only your messages”, “Actions and changed files” or “Errors and alerts”. **F11** goes to the next view and **Shift+F11** to the previous one. When you switch, Ctrl+IA says the view and how many messages it has, and keeps you on the same message or, if it isn't shown, on the closest earlier one that is. The list label says the chosen view. New messages keep arriving even if the view doesn't show them; search, the lists and export use the whole conversation.

**Jumping between replies.** **F12** takes you to the agent's next reply and **Shift+F12** to the previous one, from anywhere in the window. In the message list, like NVDA's heading levels: **1** goes to your next message, **2** to the agent's next reply (or its reasoning), **3** to the next action (tool, changed file or plan) and **4** to the next notice or error; with **Shift**, to the previous one. At the end you hear the end-of-list sound and “No more… below”. **Ctrl+Alt+U** reads the agent's last reply without moving you from where you are, and **Ctrl+Alt+C** copies it. In the session list, Ctrl+Alt+U reads the chosen session's even if you don't have it open.

**How many sessions need you.** **View, “How many sessions need you or are working” (Ctrl+Alt+Shift+T)** says, without moving you, which sessions need you, which are working (with their names) and how many have unread messages. Finished, hidden and archived sessions don't count.

**What Codex allows on its own** with its automatic review no longer fills the list or is announced one by one: with “Show tools” (Ctrl+T) it appears as one more action and, with “Announce each agent action”, it's announced. What it doesn't allow is always announced, once and without cutting off what you're hearing. All of them are still in Session permissions and in the session lists, “Approvals”.

**Long sessions:** only the last 100 messages are loaded (you can change this in Preferences, Messages); Ctrl+IA says so when you open the session, for example “Last 100 of 520 messages”. The first row, “Load 100 earlier messages”, loads them with Enter; Alt+Home does it without moving the focus, and View, “Load all the session's messages” loads them all. Search, the lists and export always use the whole conversation.

### The message viewer

Enter opens the message in a viewer that doesn't block the window: formatted (real headings, lists and tables for your screen reader; the first heading always says who wrote it, and the message's own headings go below it) or as text to read line by line. Enter opens the form chosen in Preferences, Messages (formatted by default) and Shift+Enter opens the other one. The details (for example, the output of a command) go at the end. In errors, the end is “Technical details”: what the agent said, exactly as it said it, useful to understand the failure or for a report (without keys or passwords). Ctrl+F searches and F3 finds the next match; Escape or Alt+C close it; Ctrl+H says its keys. If on some computer the formatted view stops working (pages come out blank and Escape doesn't close the viewer), Ctrl+IA notices within a few seconds, tells you “The formatted view has stopped working. It's shown as text until you restart Ctrl+IA.” and shows you the same content as text, in the same window. Until you close and reopen Ctrl+IA, the user guide, messages and everything else open as text.

**View, “Read the whole conversation as a page” (Ctrl+Alt+L)** opens the whole conversation in the viewer: each message is a level 2 heading with its number, who said it and the time (with NVDA, the 2 key jumps from message to message), and the headings inside each message go one level below. It's prepared in the background, because a long conversation takes a little while. It opens formatted or as text according to Preferences, Messages.

### Reading and replying at the same time: quoting

To reply point by point to a long message:

1. Open it with Enter and read up to the point you want to answer.
2. **Ctrl+R** quotes it at the end of your reply, with “>” before each line. In the formatted viewer, select the text and press Ctrl+C before Ctrl+R (your screen reader doesn't pass the selection to the page; Ctrl+R uses what you copied from that message). In the text viewer and in the reading pane, it quotes the selection or, with no selection, the paragraph at the cursor. In the message list, it quotes the whole message.
3. **Alt+3** takes you to the reply box with the viewer still open behind it; type below the quote. **Alt+6** takes you back to the viewer where you left it.
4. Send with Ctrl+Enter when you're done.

Ctrl+R never sends or moves the focus. If you quote two or more excerpts, Ctrl+IA adds a sentence at the beginning that tells the agent you're replying in parts, below each quote (you can remove it).

### Favorite messages

Mark as favorite a reply you'll need later, and go back to it even if many messages arrive afterwards. This works in any session and with any agent, including sessions from other programs and imported ones.

- **Ctrl+Alt+F** marks or unmarks the chosen message (in the list, in the reading pane, in the View menu or in its context menu).
- **Alt+Up Arrow and Alt+Down Arrow** go to the previous or next favorite (“Favorite 2 of 5”, who wrote it and how it begins), even if it's among the messages not loaded yet. In the reading pane, they bring it into the pane.
- **Ctrl+Alt+Shift+N** writes a one-line note (up to 200 characters) to remember why you marked it; if it wasn't a favorite, it marks it with the note; if you leave the note empty, it removes it. You hear the note when you go to the favorite, and it appears in Indicators (“Favorite: note”).
- **Ctrl+Alt+Shift+F** (“Favorite messages...”) gathers the favorites from all sessions, most recently marked first, with the beginning of the message, its note, the session, who wrote it and the date. Enter takes you to the message, F2 changes the note, Ctrl+C copies the text, Delete removes it from favorites after asking (the message isn't deleted), and the context menu adds “Copy session title”.
- Permanently deleting a session also deletes its favorites.

### Message context menu

Ctrl+C copies the text and its details. The Applications key also offers: view formatted or as text, copy only the text or only the details, “Read aloud”, quote (Ctrl+R), new session from the message (Ctrl+Alt+N), fork from here, send the reply or the plan to another session (Ctrl+Alt+R), mark as favorite and the note, go to the previous or next favorite, and open the code blocks, links and changed files. On your own messages, it also offers “Retry from here”, “Copy to the reply box” (replaces whatever you had typed, so you can correct it and send it again) and, in Ctrl+IA sessions, “Resend...” (only the text, without attachments) and undo or redo file changes from that message. The “Load earlier messages” row has “Load earlier messages” and “Load all messages”.

### Properties and export

**Alt+Enter** shows all the session's details in the viewer: title, agent, status, origin, computer, folder (and, if it's a git repository, its branch and whether it's a normal repository, an isolated copy or a submodule), model, dates, groups, favorite, hidden or finished, unread, IDs, context used and, in Ctrl+IA sessions, the effort, the mode, what's allowed and which session it continues from. It also shows the agent's task list and the PR, if there are any. If the properties viewer (or the usage viewer) was already open, it just comes to the front: close it and press the shortcut again to see it up to date.

**Ctrl+E** saves the whole conversation as “Markdown”, “Web page” or “Text”, with the agent, the folder and the origin. To save many sessions at once, each in its own file, see “Export many sessions to separate files”.

## Search

- **In the session:** with the focus on the messages or the reply, press Ctrl+F, type and press Enter: it goes to the next message that contains all the words (in the text or the details, ignoring case and accents), including messages not loaded yet. F3 finds the next one and Shift+F3 the previous one (with no previous search, they open the search box). In the session list, or with no session open, Ctrl+F filters the session list.
- **In all sessions:** Ctrl+Shift+S. Type in “Search” (Alt+S) and press Enter; if it's already filled in with the last thing you searched for in a session, the search starts on its own. “Results” (Alt+R) shows the session, who wrote it, an excerpt and when, up to 500 results. Enter opens the session at that message; the context menu copies the message or the session title. While it's searching, the button is “Stop” (Alt+T) and Escape stops the search; otherwise, Escape closes the dialog. It searches Ctrl+IA sessions, imported sessions, Claude Code and Codex sessions from other programs, and Ollama app chats; not Antigravity sessions (their messages can't be read) or the contents of sessions on SSH computers.

## Session lists

They gather the code, links, changed files and more, so you don't have to look for them message by message. They work with all agents, including sessions from other programs.

**Opening them:** Ctrl+Shift+I (opens on the last page you used, while Ctrl+IA stays open), or directly Ctrl+Shift+B (code), Ctrl+L (links), Ctrl+Shift+D (changed files) and Ctrl+Shift+J (tasks). Ctrl+Shift+C, from the main window, copies the last code block without opening them.

**Inside:** Ctrl+Tab and Ctrl+Shift+Tab switch pages, Ctrl+1 to Ctrl+9 and Ctrl+0 go to the first ten pages, and Escape or “Close” (Alt+C) close the lists. At the top there are two controls:

- **“Show” (Alt+W, or Ctrl+T from anywhere):** “The whole session” or “This message or turn”, meaning the message you had chosen when you opened the lists. In code and links you only see what's in that message; in the other pages, what's in its turn (from your message to your next one). This setting is remembered.
- **“Filter” (Alt+F or Ctrl+F):** keeps only the items that contain the words you type, ignoring case and accents. The label says how many remain (“Links (3 of 12)”). Down Arrow or Enter go to the list; Escape clears the filter (if it's already empty, it closes the lists). Each page remembers its own filter.

**The fifteen pages:**

1. **Code blocks** (Ctrl+1): language, first line and number of lines.
2. **Links** (Ctrl+2): web addresses and paths the agent mentions (such as `app/main.py:42`), with their type: “Web”, “File”, “Network file” or “File that does not exist”.
3. **Changed files** (Ctrl+3): what the agent and its subagents created or modified, with “+12/−3” (with Antigravity, only the path). Files changed with terminal commands may not appear.
4. **Commands run** (Ctrl+4): “OK”, “Failed” or “No result”.
5. **Agent tasks** (Ctrl+5): “Pending”, “In progress” or “Done”; the label says how many are done.
6. **Subagents** (Ctrl+6): type, status, steps and edits.
7. **Review findings** (Ctrl+7): file, line, category, verdict (“Confirmed” or “Possible”) and result (“Pending”, “Fixed”, “Skipped” or “Not needed”).
8. **Decisions** (Ctrl+8): the questions the agent asked you and the plans it proposed, with your answer (only in Ctrl+IA sessions).
9. **Errors** (Ctrl+9): tools and commands that failed (including the ones you rejected) and error alerts.
10. **Commits** (Ctrl+0): the agent's commits, with their message, hash, branch and whether they succeeded, and its git pushes.
11. **Issues and PRs** (with Ctrl+Tab): the GitHub issues and PRs mentioned (“owner/repo#12”, “#12” from the session's repository, or links).
12. **Files read** (with Ctrl+Tab): what the agent read and how many times.
13. **Your messages** (with Ctrl+Tab): the ones you wrote.
14. **Approvals** (with Ctrl+Tab): what Codex's automatic review decided in the session, most recent first: the action, whether it allowed it, its risk and when. Enter shows the decision with its reason; Ctrl+C copies the command. Only in Codex sessions with a mode that has automatic review.
15. **Uncommitted changes in git** (with Ctrl+Tab, the last page): the files in the session folder with changes that aren't in a commit yet (modified, deleted, renamed and new), with their added and removed lines and their folder, including what the agent changed with terminal commands. Git is queried when the window opens, without making you wait; F5 queries it again. Enter shows the changes (for a new file, its contents); the other keys are the same as for files. If the folder isn't a repository or the session is on another computer, the page says so.

Codex sessions also fill the errors, commits and files read pages from their commands.

**With each item:**

- Enter: see it in full (the block, the file's changes, the command with its output, the task, what the subagent did, the finding, the decision, the error or the commit), open the link or the issue in the browser, read the file, or go to your message.
- Ctrl+C: copy it (for a commit, the hash). Ctrl+Shift+C: the file's current contents, the command's output, the error details or the commit message.
- Ctrl+S: save the block as a file or the changes as a diff file (always the originals).
- Alt+Enter: go to the message where it appears.
- On files, paths and findings: Ctrl+L reads the file as it is now (text files, up to 2 MB); Ctrl+O opens it with its program; Ctrl+E opens it in your code editor (for a finding, at its line); Ctrl+Shift+E shows it in File Explorer. For security, executables, scripts, shortcuts and other files that would run when opened are never opened with their program (also if the name ends in a period or a space, such as “programa.exe.”), and nothing here modifies your files.
- Ctrl+R on a finding prepares a message for the agent to fix it, and in “Your messages” it quotes the message; it closes the lists and leaves the text in the reply box without sending it (in sessions from other programs, it copies it to the clipboard).

A file's changes are read with words (“Line 12, added: …”); you can change this in Preferences, Messages. If the agent renamed the file, the first thing you hear is “Renamed from:” with its previous name, and the list says so in its row.

## Working with several agents

### Sending the reply to another session

To have one agent review or answer another agent's work (for example, Codex reviewing Claude's work): choose the reply or the plan in the message list (or, from anywhere else, the agent's last reply is used) and press **Ctrl+Alt+R**.

1. “Send to” (Alt+O): your Ctrl+IA sessions, of any agent, except this one, hidden ones and archived ones. The session that sent you the last thing you received appears first (while Ctrl+IA stays open), so Ctrl+Alt+R and Enter send the reply back. The last item in the list is **“New session...”**: it opens that dialog with the reply as the first message, so you can choose the agent, the folder and the mode. It suggests this session's agent and folder.
2. “Also start an automatic conversation between the two sessions” (Alt+C): besides sending the reply, the two sessions keep talking on their own, and the one that receives it answers first. Checking it enables “Maximum turns” (Alt+U) and “Approve each handoff manually” (Alt+P); the next section explains them. If it isn't possible with the chosen session (for example, because it's still working), the checkbox itself says why.
3. “Message” (Alt+M): the reply, with a first line saying which agent wrote it and in which session, so the other agent knows these aren't your instructions. Change it if you want. With the automatic conversation, whatever you add after the reply reaches the other agent as your own words, not as part of what the first agent said.
4. Ctrl+Enter, Enter in the list or “Send” (Alt+S). It's sent as if you had typed it there (if that session is working, it goes to the queue) and Ctrl+IA takes you to that session so you can hear its reply. With “New session...”, that dialog opens and the message is sent when the session is created.

A forwarded message never answers questions or grants permissions for you. You can send up to 32,000 characters to Codex. If the dialog title says the session is still working, what you send may be an intermediate step. If sending fails, the text stays in the other session's reply box.

### Automatic conversation between sessions

To have two sessions talk to each other on their own for a few turns (for example, Claude writes and Codex reviews), with any agent: open the session that should start and press **Ctrl+Alt+Shift+R**. You can also start it with a reply that's already written, from Ctrl+Alt+R (previous section).

- “First session, the one that starts” (Alt+F, read-only), “Second session” (Alt+S, where the focus starts), “Template” (Alt+M), “Task for the first session” (Alt+T; Enter inserts a new line), “Maximum turns” (Alt+U; from 2 to 20, 4 by default, counting the replies of both sessions), optional instructions for the first session (Alt+R) and the second (Alt+N), such as “review and point out bugs, without changing files”, and “Approve each handoff by hand” (Alt+O). Ctrl+Enter or “Start” (Alt+A). Both sessions must be idle, and there can only be one conversation at a time.
- **Templates:** they fill in the instructions for both sessions, which you can change afterwards. They are Builder and reviewer (one builds and the other reviews without touching files), Second opinion, Debate, and Plan and execute (one plans and the other carries it out). They only write instructions: they don't change what each session is allowed to do, so check each session's permission mode first if you need one of them to be unable to touch anything.
- **Usage limits:** before starting, Ctrl+IA checks the account limits of both agents (without sending messages or using up quota) and, if either one reaches the percentage set for the limits alert in Preferences, it tells you and asks whether you want to start anyway. If you say no, what you wrote stays in the reply box. If that alert is set to 0, nothing is checked.
- Ctrl+IA sends the task to the first session; when it finishes, it passes its reply to the second one (with a line saying who it comes from and the list of files it changed in that turn, so it knows what to look at), and so on. Each turn is announced (“Turn 3 of 8: Codex replies to Claude”) and each message stays in its own session.
- **Approve each handoff by hand:** with this option, when an agent finishes, Ctrl+IA alerts you and its reply waits. Press **Ctrl+Alt+Shift+E** (“Review the conversation handoff”, in the Session menu) to see it: “Continue” (Alt+C or Ctrl+Enter) passes it on exactly as it is in the box, so you can change it or add your own text; “Stop the conversation” (Alt+S) ends it, and “Later” (Alt+L or Escape) closes the dialog and the handoff keeps waiting.
- **Ctrl+IA never answers for you:** if an agent asks for permission or asks a question, the conversation pauses and alerts you; answer with Ctrl+Shift+A, and the conversation continues when that agent finishes.
- **A plan approved without starting:** if you approve the plan of one of the two sessions with “Approve without starting yet”, the conversation waits when its turn ends (“The plan from ... is approved, but it shouldn't be started yet”). Ctrl+Alt+Shift+E opens its reply: “Continue” passes it to the other session (you can change it first), and “Stop the conversation” ends the conversation.
- **Usage credits:** the handoff never sends a message that would be charged in usage credits. If that happens, it stops and the message stays in the reply box with the reason.
- **Typing while they talk:** with one of the two sessions open, what you send goes to that session. To address the other one without switching sessions, start with @ and its name (“@Codex also look at the tests”, or use the session title), with “@ambos” for both, or with its name and a comma (“Codex, what's failing?”). If both sessions use the same agent, use the title. What you write to them is separate: that session answers you, its answer isn't passed to the other one and doesn't count as a turn. The handoff continues afterwards.
- **It ends** when an agent writes [FIN] (they're asked to do so when they're done), when the maximum is reached, if a turn fails, adds nothing new or doesn't fit in Codex, if the replies repeat, if the two agents just thank each other two turns in a row, or if you stop it: Session, “Stop the conversation between sessions” (the agent finishes its turn, but the reply is no longer passed on), or Ctrl+. in either session (it stops immediately). Ctrl+IA always says why it ended.
- **Ctrl+Alt+Shift+C** (“View the conversation between sessions”) shows everything they said to each other, interleaved: the current conversation or the last one, even after closing Ctrl+IA. In Session, “Saved conversations between sessions” gathers them all: Enter shows the chosen one and Delete deletes it (each session's messages aren't touched). If you permanently delete one of the two sessions, its saved conversation is also deleted.

Tip: have one session write and the other only review; if both change files in the same folder, one can undo the other's work.

## Undo file changes

Before sending each of your messages, Ctrl+IA saves a snapshot of the files in the session folder to a separate repository (in data\cache), which never touches your git repository. That way you can return them to how they were before any of your messages, including what the agent changed with terminal commands. This works with Claude Code, Codex, Antigravity, Gemini and ACP agents; in SSH sessions, only with Claude Code (with its own system, which only undoes what it changes with its editing tools).

1. In the message list, go to one of your messages and press **Ctrl+Alt+Z** (or use the Session menu or the message's context menu). On an agent reply, the message of yours that triggered it is used; outside the list, your last message. The agent must be idle.
2. A window opens with “Files” (Alt+F) and what will happen to each one: “Will be restored to how it was”, “Will be deleted (the agent created it)” or “Will be recreated”. “Notices” (Alt+N) lists, if there are any: files you changed yourself afterwards (they're also undone; “Redo” recovers them), files open in another program (not touched), folders that are a different repository (not undone), files larger than 5 MB (not saved) and new commits in your repository (the files go back, the commits stay).
3. Press “Undo” (Alt+U). “Cancel” (Alt+C, Escape or Enter outside the list) is the default button. The list's context menu copies a file's path or the whole list.

A notice stays in the conversation and, with your next message, the agent learns which files were restored. **Ctrl+Alt+Shift+Z** redoes the last undo (“Redo” button, Alt+R); over SSH you can't redo.

No restore points are saved in your user folder, the Desktop, Documents, Downloads, the root of a drive, network folders or folders with more than 50,000 files, or with Ollama. Only what git doesn't ignore is saved: whatever your .gitignore excludes, and node_modules, .venv, build, dist or .git, isn't saved or restored. If saving the restore point takes more than 5 seconds (or Git is missing), the message is sent without it; you're told when you try to undo. Restore points are deleted after 30 days, when there are more than 50 per session or when the session is deleted. This needs Git for Windows 2.26 or later. You can turn it off in Preferences, Agents.

## PRs and automatic checks

When an agent uploads its work to GitHub, it usually opens a PR (a proposal of changes), and GitHub runs automatic checks (build, tests) that pass or fail. Ctrl+IA checks this for you with gh and your GitHub sign-in, read-only, in the sessions on this computer whose folder is a GitHub repository, with any agent.

- **Alerts:** in sessions that are open or were used in the last 3 hours, it checks the PR every minute while checks are running and every 5 minutes otherwise. It alerts you once about each change, with a sound and a notification: “The checks for PR 12 in “Web” failed: tests” or “passed”, when the PR is merged and when changes are requested in the review. If there's no gh, sign-in, connection or PR, it stays silent. You can turn it off in Preferences, Announcements.
- **Session, “PR and checks”** (also in the session list's context menu): “PR status...” (Ctrl+Alt+P: number, title, link, branch, state, review, whether it can be merged and each check), “Open the PR in the browser”, “Copy the PR link”, “Read the checks failure...” (the log lines where it failed; GitHub deletes them after 90 days) and “Ask the agent to fix it” (leaves the message with the failure in the reply box, without sending it).
- Properties and Turn status show the latest known state of the PR.

## Agent tools

**Session, “Agent tools...” (Ctrl+Alt+H)** says what the session's agent has loaded, in a text you can copy: MCP servers and connectors with their status (“connected”, “couldn't start”, “needs you to sign in”), plugins and skills (including skills from the catalog) and, with Claude Code, its subagents and how many tools it has. It's complete with Claude Code (after its first message) and Codex; with Antigravity and ACP agents, it only shows Ctrl+IA's tools.

### Session MCP servers

**Session, “Session MCP servers...” (Ctrl+Alt+M)**, with Claude Code, tells you the current state of the session's MCP servers and connectors and lets you fix them without leaving Ctrl+IA. If there are none, it explains how to add them.

- **The window:** “Servers” (Alt+S), a list with the server, its status, how many tools it has, where it comes from and the reason if it fails; “Details” (Alt+D), with the command or address and the full reason; and “Close” (Alt+C).
- **Enter** does what the server needs: it reconnects it or, if it asks you to sign in, opens the page or the console to do so.
- **Ctrl+R** reconnects the chosen server and **Ctrl+Shift+R** reconnects all the failing ones. Do this while Claude is idle: while it's reconnecting it doesn't handle anything else, so Ctrl+IA doesn't let you do it in the middle of a reply.
- **Ctrl+D** disables or re-enables it **only in this session**, without touching the agent's settings; this applies from your next message. **Ctrl+Shift+D** does it in the agent's settings for that folder (so it also applies in the terminal, in its app and in new sessions), and asks first.
- **Ctrl+L** signs in: if the agent provides a sign-in page (including for claude.ai connectors), it opens in your browser; when you're done, come back and press Ctrl+R. If it doesn't, it opens a console with `claude mcp login` and the server name and, when you close the console, reconnects the server.
- **F5** checks the status again. The Applications key opens the menu with all the actions.

If Claude Code is closed (it closes on its own after a while without messages), you see what it reported last time, and everything reconnects with your next message.

**When Claude Code starts**, Ctrl+IA waits for your servers to connect, up to the time you choose in Preferences, Agents (30 seconds by default, per server), and alerts you if it takes more than a few seconds. If a server doesn't connect, it tells you in the conversation, only once and with the reason, and retries it only when Claude finishes replying; if it connects then, it tells you that too.

### Ctrl+IA tools for agents

Ctrl+IA gives agents three tools of its own, which only affect their own session and appear as “ctrlia”; Claude Code also has the ones described in “Claude Code session commands”, right after this section:

- **Alert you** about something (up to 300 characters, at most one alert every 10 seconds): Ctrl+IA tells you with speech and braille and leaves it in the conversation; if it's urgent, as an important alert; if you're in another program, with a sound and a notification.
- **Mark the session as finished,** like Ctrl+D (if it's working, when it finishes; if you write to it again, it's reactivated).
- **Rename the session** (up to 80 characters).

Just ask naturally: “let me know when the tests finish”, “when you're done, mark the session as finished”. Each use leaves a Ctrl+IA message in the conversation. They work with Claude Code (also over SSH), Codex, Antigravity, Gemini and ACP agents on this computer; with Antigravity, Ctrl+IA adds the rule that allows them to its settings (you can see it in “Antigravity permission rules”). You can turn them off in Preferences, Agents, and the change applies when each session's agent starts again.

### Claude Code session commands

Some Claude Code commands and skills are designed for its desktop app (such as /wrap, if you have it) and need to see and organize your sessions. In your Claude Code sessions in Ctrl+IA they work the same way, because Ctrl+IA gives Claude those tools; they appear as “ccd_session_mgmt” in “Agent tools”. These are their limits:

- **Without asking you**, it can only see the session list, including sessions from other programs, with their details: title, agent, folder and status. It doesn't see their messages.
- **With your permission**, it can search for text in another session's messages and read its latest messages. Think about it before allowing it: what it reads goes to Anthropic like the rest of your conversation, even if it's a Codex session or one from another program. It's treated as data, with recognizable passwords and keys hidden.
- **With your permission**, it can archive a Ctrl+IA session, which is the same as Organize, “Hide”: nothing is deleted. It alerts you and leaves a message in the conversation; the session moves to View, Show, Hidden, and Organize, “Unhide” brings it back (you can also ask Claude to do it).
- **It can't** touch sessions from other programs or imported ones, which are read-only; nor hide its own session, a session that's working, the one you have open or a favorite.
- **It has no way** to delete sessions, write in another session, stop it or change its options.

It makes at most 60 queries, 10 searches and 10 changes per minute in each session. If a command asks for something that isn't available, Claude tells you or continues without it. They're controlled by the same option in Preferences, Agents, as Ctrl+IA's tools: if you turn it off, Claude doesn't get these either.

## Skills

A **skill** is a folder with a SKILL.md file that explains to the AI agent how to do a specific job: review accessibility, write tests, translate an application… The AI agent (Claude Code, Codex…) is the one doing the work; the skill is the instruction sheet it reads to do it well. At the start, it only sees each skill's name and description, and it opens its SKILL.md when the task fits or when you ask it to. Ctrl+IA keeps your skills in a catalog, and in each session you choose which ones it uses, with any AI agent.

### Sample skills

Ctrl+IA comes with 14, designed for programming Python desktop applications with wxPython that are accessible with a screen reader: accessibility, updater, audit, SQLite database, NVDA add-on, configuration, documentation, virtual environment, threads and tasks, logging, new project, tests, HTTP networking and translations. The first time, they're added to the catalog in the “Ejemplos de Ctrl+IA” category, with “(example)” after the name. They're yours: use them, change them or remove them; “Restore the sample skills”, in the manager, brings back any that are missing. They're in the program folder (data\skills_ejemplo): if you want to change their SKILL.md, first copy their folder somewhere else and add the copy, because an update replaces them.

### Skill manager

Tools, “Skill manager...” (**Ctrl+Alt+G**). At the top are “Category” (Alt+T; “All”, “No category” or a specific one) and “Search” (Alt+S or Ctrl+F; in the name, description, notes and folder). The “Skills” list (Alt+K) has name, category, description, folder and status (“Available” or “Not found”).

- **Add from a folder** (Ctrl+O): finds all the folders with a SKILL.md inside it and shows them in a checkbox list (Space checks; Ctrl+A and Ctrl+Shift+A, all or none): new ones are checked and the ones you already have show “(already in the catalog)”. “Skills found” (Alt+F); below it, “Category of the selected skill” (Alt+T; it suggests the one in the SKILL.md or the name of its subfolder, and the context menu applies it to all the checked ones), “Details” (Alt+D) and “Update the description of those already in the catalog” (Alt+U). “Add the checked ones” (Alt+A).
- **Add one** (Ctrl+I): you choose its folder and review its name, description, category and notes.
- **Create a new one** (Ctrl+N): name, description, category, notes and the folder where it's created (by default, data\skills). Ctrl+IA creates a template SKILL.md in English and offers to open it in your editor.
- With a skill chosen: Enter shows its SKILL.md, F2 edits its details (only in the catalog, never in the SKILL.md), Ctrl+E opens the SKILL.md in your editor, Ctrl+Shift+E opens its folder, Ctrl+C copies the SKILL.md path and Delete removes it from the catalog (Enter answers “No”). The folder is never deleted, unless you created it from Ctrl+IA and confirm that separately.
- F5 checks the catalog: it marks what's no longer there and, if the description in any SKILL.md has changed, asks whether to use it.
- The Applications key or “Actions...” (Alt+O) have all the commands, plus “Restore the sample skills”, “Export the catalog” and “Import a catalog” (the details and paths, not the contents of the SKILL.md files).

### Using them in a session

In “New session” (or “Session options”, from the next message), check the skills you want with Space (Ctrl+A all, Ctrl+Shift+A none); the category filters the list without losing what's checked, and its context menu shows the SKILL.md. Each AI agent receives them in its own way, without you doing anything:

- **Claude Code** loads them as the session's own skills (“ctrlia-skills:name” in Ctrl+Alt+H) and can read their folders without asking your permission, read-only. It always uses your current folder: Ctrl+IA links it and never copies, changes or deletes it.
- **Codex, Antigravity, Gemini and ACP agents:** with your first message (and every time the list changes), Ctrl+IA tells them which skills they have and where each SKILL.md is, and they read them when needed. In the list, you see your message exactly as you wrote it.
- **Ollama and SSH sessions** receive the contents of the SKILL.md (up to 12,000 characters), without the other files in its folder.

Ask for it (“use the tests skill to…”) or let the agent use it when the task fits. Don't confuse skills with **subagents**: subagents are helpers that the AI agent itself launches separately to share out the work (they appear in the session lists, on the “Subagents” page).

## Organize

- **F2** renames (for sessions from other programs, only in Ctrl+IA).
- **Ctrl+Shift+X** marks or unmarks a session as favorite: its title starts with “Favorite:” and favorites have their own view.
- **Delete** hides it without deleting anything (“Hidden” view; Organize, “Unhide”).
- **Shift+Delete** permanently deletes a Ctrl+IA session and its messages, after you confirm (“No” is the default). Sessions from other programs can't be deleted from here (Ctrl+IA explains why): hide them with Delete. For an imported session, it deletes the copy.
- **Several at once:** Organize, “Hide several sessions...” and “Delete several Ctrl+IA sessions...” open a checkbox list with each session's title, source and folder. Check with Space (Ctrl+A checks all visible ones, “Filter” with Alt+F) and press OK. In the context menu, “Check those with no folder or whose folder no longer exists” checks at once the ones that are no longer any use for working (those on your SSH computers only if they have no folder). Hiding deletes nothing: they stay in View, Show, Hidden. Deleting asks first, only works for Ctrl+IA sessions (imported ones and kept copies too) and skips the ones that are working; the conversation the agent keeps is not touched. To start from scratch: hide the ones from other programs and delete the Ctrl+IA ones.
- **Ctrl+D** marks it as finished: it no longer appears in “Needs you”, “Working” and “With unread replies”, and its new replies are cleared (useful if an old session keeps saying “Needs you”). Pressing Ctrl+D again reactivates it, and it reactivates on its own when there's new activity.

### Session report

Tools, “Session report...” (**Ctrl+I**): all sessions, including hidden, archived and imported ones, with how much space they take up and their messages, so you can decide what to hide or delete. “Totals” (Alt+T): how many there are, how much space they take up, by agent and origin, and the ten largest. “Show” (Alt+W), “Sort by” (Alt+R; by size by default) and “Filter” (Alt+F). In “Sessions” (Alt+S): Enter opens the session, Alt+Enter shows its details, Delete hides or unhides it and Ctrl+D marks it as finished or reactivates it. Buttons: “Open session” (Alt+O), “Session details” (Alt+D), “View as document” (Alt+V), “Save...” (Alt+E, Markdown or CSV) and “Copy” (Alt+Y); these last three always include all sessions. It doesn't include the text of the messages; it can't count anything for Antigravity.

### Groups

A group gathers sessions from a project, a research task or a client; a session can be in several groups, and a group can have different agents. **Ctrl+G** adds the session to a group (the last option creates a new one); Organize has “Remove from a group...” and “Move to another group...”; “New session” creates the session already inside a group.

**Ctrl+Shift+L** (“Session groups”): in “Groups” (Alt+G), Enter opens the group, F2 renames it, Alt+Enter edits its details, Delete deletes it (not its sessions), Ctrl+N creates one, Alt+Up Arrow and Alt+Down Arrow change the order and Ctrl+E exports the whole group; the context menu adds “Show in the main list”. Buttons: “Open”, “New...”, “Rename...”, “Edit...”, “Delete” and “Close”. A group's details are “Name” (Alt+N), “Description or notes” (Alt+D), “Agent for new sessions” (Alt+A; “The usual one (Preferences)” or Claude, Codex, Antigravity or Gemini) and “Working folder for new sessions” (Alt+F, with “Browse”, Alt+B).

**An open group** has “Group description” (Alt+G) and “Sessions” (Alt+S), in the order you decide:

- Enter opens the session; Ctrl+N creates one inside the group; Insert adds sessions, which you check with Space (Ctrl+A and Ctrl+Shift+A; hidden sessions aren't listed).
- Delete takes it out of the group, Ctrl+M moves it to another group, Ctrl+G also adds it to another group, F2 renames it and Ctrl+C copies the title.
- Alt+Up Arrow and Alt+Down Arrow change its position; the context menu has “Sort group by” and “Remove several sessions...”.
- Ctrl+F filters (Escape clears the filter first; while filtered, you can't reorder), Alt+Enter edits the group and Ctrl+E exports it: all its sessions in one Markdown, HTML or text file, with a table of contents.
- Buttons: “Open session”, “New session in the group...”, “Add sessions...”, “Remove from group”, “Edit group...”, “Export group...” and “Close”. A session that no longer exists appears as “Session not available”.

## Sessions from other programs

Ctrl+IA also shows, read-only, the conversations you already have (Source column):

- **Claude Code:** from the terminal, the desktop app, Cowork and others (editor extensions). The ones you archived in the app are in the “Archived” view.
- **Codex:** its app and its terminal (if Codex is installed).
- **Antigravity:** its app and Antigravity CLI. Their messages can't be read (they use their own format): you see the title, the folder and the steps, and a notice explains how to continue them.
- **Ollama app:** its chats, which you can continue.
- **Your computers over SSH:** their Claude Code sessions and their Codex threads (see “Sessions the other computer already has”).

In Preferences, History, you choose which ones are shown. Ctrl+IA never changes those files. If the conversation no longer exists and there is no copy, the row says “conversation not available”.

**Kept chats.** Claude Code deletes old conversations (after 30 days by default). So you don't lose them, Ctrl+IA copies the ones from the terminal, the Claude app and Cowork that appear in the list into its data folder (data\conservadas), little by little and without slowing anything down. If the original disappears, the session stays where it was: the status says “the original is gone”, the source says “kept copy”, and a notice explains it when you open it. You read it, search it and export it as always, read-only. Claude Code no longer remembers it, so to continue it Ctrl+IA creates a new session that tells it the conversation (see “Continuing an imported session”); Ctrl+O can't open it in the app. Shift+Delete deletes the copy forever. The copies don't expire and aren't encrypted. You turn this off in Preferences, History, which also says how much each agent keeps.

- **Reading them:** like any other session (search, copy, export, lists). If you type, Ctrl+IA offers to continue it here.
- **Following live:** if you open a Claude Code session that another program is using, its new messages appear on their own and are read aloud (you turn this off in Preferences, History).
- **Continue here:** see “Continue here”.
- **Picking up what you did in the terminal (like `/resume`):** you don't need anything special. The Claude Code sessions you started in the terminal appear in the list with the source “Terminal”, most recent first (the “Opened in the terminal” view leaves only those, and Ctrl+F filters by title or folder). Choose one and press Ctrl+Shift+N (“Continue here”): Claude remembers the whole conversation. If you want to continue the same session, without a copy, so you can go back to the terminal later with `claude --resume`, turn on “follow the original” in Preferences, History (see “Continue here”).
- **Ctrl+O** (“Open in the agent's app”) opens it in its app: with Claude Code, the ones from the app, Cowork, the terminal and also the ones created in Ctrl+IA (the first time, the Claude app imports it, the same conversation, and from then on it shows in its list); with Codex, its threads and the ones created here; with Antigravity, its app. First, Ctrl+IA stops keeping the session open so two programs don't write to it at once; if the agent is working, it opens it anyway and warns you not to write there until it finishes. If you later write here again, the agent remembers what you did in the app, even if it doesn't show in the list. Don't use it in both places at once.

### Recovering Claude Code sessions

Some Claude Code conversations are on your disk but don't appear in the list:

- **The ones you created in Ctrl+IA, if you lost its data folder** (for example, when deleting the Ctrl+IA folder and downloading it again): Ctrl+IA no longer remembers they were its own.
- **Those of other programs** that use Claude Code internally.
- **Those of the Claude app that the app no longer shows:** the ones you deleted in it or the ones it lost when you uninstalled and reinstalled it (the app keeps its list separately from the conversations, and reinstalling it empties it).

Tools, “Recover Claude Code sessions...” finds them, on this computer and on your SSH computers, and shows them in a checkbox list with their title, where they come from and their folder. Check the ones you want and choose:

- **“Recover them in Ctrl+IA”:** they become Ctrl+IA sessions that continue the same conversation, with all their messages, as if they had never been lost.
- **“Open them in the Claude app”** (only those on this computer): the Claude app imports them again and they show in its list once more.

Nothing in Claude Code or its app is deleted or changed. If the Claude app still has sessions that say their folder no longer exists, archive them from their menu in the app itself: Ctrl+IA doesn't touch the app's files.

## Taking your sessions to another computer

To gather the sessions from several computers in a single list (or as a backup), you carry the file:

- **Export:** File, “Export several sessions...”, with “Format” (Alt+F) set to “A .zip file to take them to another computer”, which is the default. “Which sessions” (Alt+W): the selected one, the visible ones, all of them or the ones in a group; “Sessions to export” (Alt+S), with check boxes, “Check all” (Alt+A) and “Uncheck all” (Alt+U); “Include what the tools did” (Alt+T, checked; uncheck it for a smaller file with less private data). “Export...” (Alt+X) creates a .zip with a Markdown copy of each session that you can read without Ctrl+IA. Treat it as private: it can contain passwords that appeared in a command.
- **Import:** on the other computer, File, “Import sessions...”. Ctrl+IA tells you how many are new, updated, unchanged or skipped (the ones exported from this same computer). They show with the source “Imported from” and in the “Imported from another computer” view. They keep their favorite mark and their groups. You can read, search, group, export and rename them; you continue them with “Continue here” (see “Continuing an imported session”). Importing again doesn't create duplicates. File, “Delete imported sessions...” removes all of them, and Shift+Delete removes one.
- **BasiliskLLM conversations:** “Import sessions...” also opens the .bskc files that BasiliskLLM saves, and you can choose several at once. Each conversation comes in as an imported session (read-only, with “BasiliskLLM” as the computer), with its system instructions, your messages and the replies; attachments aren't brought in, but they are named in the message that carried them. You continue it with “Continue here” with the agent you choose. Importing the same file again updates it.
- **VoLlama conversations:** “Import sessions...” also opens the .json files that VoLlama saves (choose “VoLlama conversations (*.json)” as the file type, or the first one, which shows them all), and you can choose several at once. Each conversation comes in as an imported session, read-only, with “VoLlama” as the computer and the file name as the title. The instructions at the start go into a first message, “Instructions from the original conversation”; then come your messages and the replies. The reasoning, the tool calls and their results aren't brought in, and when it finishes Ctrl+IA tells you if there were any. If the file is damaged or isn't a VoLlama conversation, nothing is imported. You continue it with “Continue here” with the agent you choose, and importing the same file again updates it.

To take all of Ctrl+IA to another computer, copy the whole program folder, including data.

### Exporting many sessions to separate files

To read your sessions without Ctrl+IA, keep them next to a project or pass them to another program, each in its own file:

1. File, “Export several sessions...”. Choose the sessions as in the previous section.
2. In “Format” (Alt+F), choose “One Markdown file per session”, “One web page per session” or “One text file per session”.
3. In “Destination folder” (Alt+D), type the full folder path or find it with “Choose folder...” (Alt+C). If it doesn't exist, it is created.
4. “Export...” (Alt+X).

It runs in the background: you can keep working, Ctrl+IA tells you how far along it is every few seconds, and when it's done it gives you a summary with how many it saved and which ones it couldn't, with the reason. A session that fails, or that has no messages, doesn't stop the others.

Each file is named after the session. **Nothing is ever replaced:** if there is already a file with that name, the new one gets a number, like “My session (2).md”, so exporting twice to the same folder doesn't overwrite what was there. These files can't be imported into another Ctrl+IA; that's what the .zip is for. Treat them as private, just like the .zip.

## Backups

If you lose or replace your computer, what the agents keep on it is lost: signing in on another computer doesn't bring it back. Tools, “Backups” saves in a single .zip file the history, the memory and the settings of Claude Code, Codex, Gemini CLI and Antigravity (whichever you have) and your Ctrl+IA data: sessions, groups, settings, skills, kept chats and custom sounds.

**It never includes the agents' sign-ins or keys.** On a new computer you sign in again. It can include whatever appeared in a conversation, such as a password in a command, or a key typed by hand in a settings file: treat the backup as private.

- **Back up now (Ctrl+Alt+B):** “Folder where the backup is saved” (Alt+F) and “Browse...” (Alt+B); another drive, a USB stick or a cloud folder is best, because on the same drive it won't survive losing the computer. It can't be inside what is being backed up, such as the data folder. “Encrypt the backup with a passphrase” (Alt+E), “Passphrase” (Alt+P) and “Repeat the passphrase” (Alt+R). “Start the backup” (Alt+S) starts it in the background: you can keep working, the status bar and speech tell you how it's going (25, 50 and 75%), and when it's done it tells you what was backed up. “Stop the backup in progress” stops it without leaving anything half done. The whole backup is read back before it's considered good: until then the file is named .parcial. If something couldn't be backed up, it tells you, and its manifest says what.
- **Encrypt:** with AES-256, including the file names. Ctrl+IA opens it with the passphrase, and so does 7-Zip if the passphrase has no ñ or accented letters (that's what has been tested; inside there is another .zip with everything). The passphrase must be 8 characters or more; the longer, the safer. **It isn't saved in the backup: if you forget it, the backup can't be opened.**
- **Schedule backups...:** “Frequency” (Alt+F): don't make them, every day or every week. “Backups to keep” (Alt+K; 5 by default). “Backup folder” (Alt+O). “Encrypt the backups with a passphrase saved on this computer” (Alt+E), “New passphrase” (Alt+N) and “Repeat the passphrase” (Alt+T): Windows protects the passphrase for your account, outside the Ctrl+IA settings, and if there is one already, leave the fields empty to keep using it. Write it down somewhere else: on another computer you'll have to type it. “Status” (Alt+S) says when the last one was made and whether the last scheduled one failed. Ctrl+IA checks this when it opens and every ten minutes; if one is due, it makes it in the background and silently, with progress only in the status bar. A backup made by hand also counts. If it fails (a disconnected drive), it tells you at most once a day and retries every hour. The oldest backups from this computer are deleted only after a complete backup: those from other computers and anything it can't identify are left alone. If the passphrase is gone, the backup fails and warns you: it is never made unencrypted.
- **Check a backup...:** you choose the file and it reads everything back, comparing it with its manifest (it asks for the passphrase if it's encrypted). It says whether it's complete, which computer it's from and when, or which files fail.
- **Restore from a backup...:** you choose the file, Ctrl+IA reads it in the background and opens the dialog. “About this backup” (Alt+B) says which computer it's from. In “Sessions in the backup” (Alt+S), with a check box for each one, the “On this computer” column says whether it's still here, whether it was already restored or whether it isn't here; all are checked except the ones still here. Space, Ctrl+A and Ctrl+Shift+A change the checks; the context menu also has “Check only the ones not on this computer”. “Restore” (Alt+R) brings them in as imported sessions, read-only: they are in View, Show, Imported from another computer, with their groups, their title and their hidden or favorite mark, and you can continue them with “Continue here”. Restoring again updates the ones that have grown and doesn't create duplicates; if a session was already there, what you changed here wins. **It never overwrites the agents' files.** The sessions from Ctrl+IA, Claude Code, Codex and Gemini CLI come back; the Antigravity ones are in the backup, but their messages can't be brought in because Ctrl+IA can't read their format.

## The agents

### Installed agents

Tools, “Installed agents...” checks each agent on this computer and says how many there are. The “Agents” list (Alt+A) has “Status” (“Installed”, “Not installed”, “Not checked”, “Checking…”, “Couldn't check”), “Version”, “Session” (“Signed in”, with your account if known; “Not signed in”; “Unknown”) and “Details”; “Description” (Alt+D) explains what it is, where it is and how to install it.

- “Install” (Alt+I), if it's missing: explains what will happen and opens a console with the official installer (Claude Code and Antigravity, their own installer; Codex, Gemini, the adapters and the known ACP agents except Goose, with npm; Ollama, with winget).
- “Sign in” (Alt+S), if it's installed: opens the agent in a console so you can sign in with your account (with Codex, choose “Sign in with ChatGPT”).
- “Check again (F5)” (Alt+N), “More actions…” (Alt+O; also Enter or the Applications key in the list: it also has “Official website” and, for Antigravity, “Permission rules…”, “Open Antigravity IDE” and “Open the Antigravity app”) and “Close” (Alt+C).

The “Available version” column shows the latest published version of the agents installed with npm and whether it's newer than yours (“1.2.0, a newer one is available” or “1.2.0, you're up to date”). It's checked in the background when the window opens and remembered for 5 minutes. Claude Code and Antigravity CLI don't let you look it up without installing it, so for them you'll only see the installed version.

To **update** an agent, select it, open its actions (Enter, the Applications key or “More actions…”) and choose “Update…”. Ctrl+IA tells you which command it will run (`claude update`, `agy update` or `npm install -g` for the package) and, if you accept, opens it in a console; when you close it, it checks the agent again. If any session of that agent is working, it doesn't update it: wait for it to finish or stop it. Open sessions may keep using the previous version until they are opened again.

When you close the console, Ctrl+IA checks it on its own and tells you how it went, for example “Codex (OpenAI): signed in as ana@example.com.” If the Claude Code or Codex session uses an API key, the details warn you that you would be charged per use. If Claude Code is installed the old way, with npm, Ctrl+IA can't use it: type `claude install` in a console (or `claude install --force`), or uninstall it with `npm uninstall -g @anthropic-ai/claude-code` and press “Install”. Agents on another computer are checked in “SSH computers”.

### What each agent can do

| Feature | Claude Code | Codex | Antigravity | Gemini and ACP | Ollama |
|---|---|---|---|---|---|
| Images and files | Yes | Yes | By their path | If the agent supports them | Text and images (with vision) |
| Permissions and questions | Yes, with plans | Yes | “Allow and retry” | Permissions | None |
| Slash commands | Yes | No | No | Its own | No |
| Send now | Yes | Yes | Stops and sends | Stops and sends | Yes |
| Add to the turn in progress | Yes | Yes | No | No | No |
| Continue here | Yes | Yes | Only the ones from its console (continues the same one) | No | Yes |
| Response styles | Yes | No | No | No | No |
| Agent tools (Ctrl+Alt+H) | Full | Full | Only the Ctrl+IA ones | Only the Ctrl+IA ones | No |
| Usage limits (Ctrl+Shift+Y) | Yes | Yes | Yes | No | Has none |
| Over SSH | Stable | Stable | Experimental | Experimental (not the known agents or adapters) | Through a tunnel, experimental |

All of them use the skills from the catalog, undoing changes (Ollama doesn't change files), the PR, the lists, favorites and the conversation between sessions. If an agent doesn't support something, Ctrl+IA tells you.

### Claude Code

Anthropic's agent, the most complete one in Ctrl+IA.

- **Models:** “Claude Code default”, “Opus (most capable)”, “Sonnet (balanced)”, “Haiku (fastest)” and, if your Claude plan includes it (Max or Ultra), “Fable”. Ctrl+IA asks Claude Code for your plan when it starts. A session that already had Fable keeps it, but if your plan doesn't include it, nothing is sent with it: Ctrl+IA tells you “Your Claude plan (Pro) doesn't include Fable, so each message would be charged to usage credits. Nothing was sent: change the model in Session options.” If Ctrl+IA has just started and doesn't know your plan yet, it checks and asks you to send again in a few seconds. **Effort:** “Default”, “Low”, “Medium”, “High”, “Very high” and “Maximum”.
- **Modes:** “Ask before each action” (the default), “Accept file edits” (edits without asking, asks before running commands), “Plan only” (proposes a plan without changing anything), “Automatic” (asks only about doubtful actions), “Don't ask: deny anything doubtful” (does what doesn't need permission or what your rules allow, and denies the rest) and “No questions (dangerous)”.
- **Permissions:** “Allow once”; “Allow for this session” (if the action works outside the folder, it also saves that folder, never a whole drive); “Always allow in this folder”, when Claude Code offers it (Claude Code writes it in the project's .claude\settings.local.json and doesn't ask again in any conversation in that folder; you remove it in “Agent settings”, Claude Code, “Project, only you”); “Allow and accept all edits” (switches the session to that mode); and “Deny”.
- **External tools (MCP and claude.ai connectors):** it asks permission for each one, with its server and the data it will receive; you can also choose “Allow all of ‘server’ for this session” or “Always allow all of ‘server’ in this folder”. In “Plan only” it always asks about the ones that can change something. If a rule says “always ask” or your organization requires it, there are only “Allow once” and “Deny”.
- If Claude finishes on its own a task it left in the background, it can reply without you writing to it. Its subagents and background commands can be followed live in “Background activity” (Ctrl+Alt+A).
- **Following the session from your phone or the web:** Session, “Follow on claude.ai (remote control)...” turns on Claude Code's remote control, after asking you: you can also follow and continue the session from claude.ai or the Claude mobile app, with your account, and the address is copied. The conversation is then also on claude.ai. Choose it again to turn it off. **By itself:** if you have “Enable Remote Control for all sessions” turned on in Claude Code (in its /config) or your organization decides so, each session turns it on by itself when it starts and tells you; in Preferences, Agents, “Claude Code remote control when each session starts” lets you choose “As Claude Code says”, “Always” or “Never”. If you turn it off in a session, that session won't turn it back on by itself. **Online:** with Remote Control on, Claude Code keeps running after each answer for the time set in Preferences, Agents, “With Remote Control, keep Claude Code online after each answer” (3 hours by default), so you can write to it from claude.ai or your phone and it answers even if you don't touch Ctrl+IA; the first time, Ctrl+IA tells you until what time. There's a maximum number of sessions online at once (“Sessions online with Remote Control at the same time, at most”, 3 by default); if it's reached, the next one doesn't stay online and Ctrl+IA tells you. Control+period in a stopped session that is still online disconnects it (“is disconnected”); it comes back online with your next message.
- **Project launcher for your phone:** Tools, “Project launcher for your phone”. With a folder running, you can **start** new Claude Code sessions that work in it, on this computer, from the Claude mobile app or claude.ai/code, while Ctrl+IA is open. “Folders” (Alt+F) says of each one whether it's running or stopped; “Add a folder...” (Alt+A, or Insert in the list) adds it and starts it; “Remove the folder” (Alt+R, or Delete) stops it and removes it; “Start or stop” (Alt+T) toggles the selected one. “Permission mode of the phone's sessions” (Alt+P): permission questions reach you on the phone. “Start them when Ctrl+IA opens” (Alt+O). The first time, Claude Code asks whether to enable its Remote Control on this computer; Ctrl+IA asks you and only enables it if you say “Yes” (Claude Code remembers it). If a folder stops by itself, Ctrl+IA tells you: usually Claude Code isn't signed in or the folder isn't trusted yet (open Claude Code in it once).
- It stays open between messages (15 minutes by default) and waits for its external tools before replying; if Claude schedules coming back to something later, Ctrl+IA tells you and keeps it open. With “Let Claude use Chrome” it can use your Chrome with the Claude extension, asking permission (not over SSH); when it's off, Claude Code starts without Chrome even if its own settings say otherwise. Ctrl+IA tells Claude what it has and doesn't have in this conversation: if Chrome is off, that it's turned on here, in Preferences, Agents; and that the browser pane and computer use from its desktop app aren't available, so it doesn't send you to turn them on and uses something else instead (searching the web, or the tools of your MCP servers). All of this is in Preferences, Agents.
- **Notices from Claude:** when it starts compacting the conversation and how it ends (with how much context was freed, or why it failed); when it changes permission mode on its own (“Claude switched to ‘Accept file edits’ mode”, for example when you approve a plan), and the session remembers it; when its service fails and it retries, with the reason in plain words and the attempt number; when it continues the turn with another model and why; and, with full reading, when it saves something to its memory. If you reach a usage limit, it says which one and when it resets. Errors include their technical details (Enter on the error).
- **More Claude Code notices:** its warnings (a hook that blocks your message, settings that aren't applied, automatic compaction giving up...), which come in English and are read as they are; when the model refuses to answer and Claude continues with another one, or there is none to use; “Auto mode is checking whether the action is safe…” while it does, and why the turn stopped if it couldn't check it; whether fast mode is on (it is always billed as usage credits); and when Claude consults its advisor (/advisor), warning you if it's Fable. Commands and skills that arrive once the session has started (for example, from an MCP server) show up in Ctrl+/ without restarting.
- **Messages from other sessions:** if another Claude session or a channel writes to yours, Ctrl+IA says who and what. If Claude Code holds it, you're asked like a permission: “Deliver to Claude”, “Deliver this one and the next ones from this sender” or “Discard” (what Escape does). What the conversation between sessions passes on reaches Claude marked as not written by you.
- **More models:** besides the usual ones, the list offers the others Claude Code gives your account (specific versions, “opusplan”, your organization's) once it has started once.
- **Send now** (Ctrl+Shift+Enter) no longer kills running commands or subagents: they keep going in the background.
- **Changing the model** takes effect right away, without restarting Claude Code. The “No questions” mode, chosen once the session has started, takes effect with your next message. If Claude Code doesn't accept a mode, it tells you and the session goes back to the previous one.
- **Shorter narration:** when it announces actions it says only the file name and, for edits, how many lines it adds and removes.
- **Always with your subscription:** if Claude Code were going to use an API key (which is charged per use), Ctrl+IA stops the message and warns you; to pay per use, turn it on in Preferences, Agents. Other notices: that it compacted the conversation, that it's retrying because of a connection problem, or that its version is old or too old for the model (type `claude update` in a console, or choose another model in “Session options”).
- **Usage credits:** when you go past what your plan includes, what follows can be charged to usage credits (paid). With Fable, if a turn starts being charged that way, Ctrl+IA stops it (as with Ctrl+.), plays a sound and warns you: “Claude Code says this turn is now being charged to usage credits, beyond what your plan includes for Fable, and Ctrl+IA has stopped it. The request that went over may have been charged...”. From then on, and until its weekly limit resets, before each message with Fable it asks whether to send it to that session with usage credits: “Use usage credits” sends it (only that message: the question comes up again with the next one), “Change the model” (Alt+M) opens Session options and “Cancel” (what Enter does, and where the focus starts) sends nothing; your message stays in the box. Messages waiting in the queue, aside questions and handoffs between sessions are never sent with credits: the queued ones go back to the reply box with the reason. With the other models, Ctrl+IA only warns you once, unless you turn on “Stop Claude when it starts spending usage credits” (Preferences, Agents): then it does the same as with Fable. The limits are called by their names: “the weekly Fable limit” (what your plan includes of Fable) and “the usage credits limit”.

### Codex

OpenAI's agent, with your ChatGPT account. You install it with the Codex app for Windows (Ctrl+IA finds its program) or, with Node.js, from “Installed agents”.

- **Models:** “Codex default” and its actual list. **Effort:** “Model default”, “Low”, “Medium”, “High” and “Very high”.
- **Modes:** “Read-only”, “Work in the project folder” (the default; asks before going outside it or using the Internet), “Project folder without asking” (what it can't do, it doesn't do), “Full access to the computer (dangerous)”, “Read-only, with automatic review” and “Project folder, with automatic review”.
- **Internet in commands:** in the modes that write to the folder, Codex commands run isolated and, by default, without network access: npm install, pip install or git push fail. If your Codex settings give them network access (sandbox_workspace_write.network_access), Ctrl+IA respects that. To give it from Ctrl+IA, turn on “Let Codex commands use the Internet without leaving the folder” in Preferences, Agents: they still can't touch files outside it.
- **Other model providers:** the conversations you had in Codex with another provider (for example, a local model) stay with that provider when you continue, fork or retry them, or ask aside; they are never sent to ChatGPT. If that provider is no longer in your Codex settings, Ctrl+IA tells you instead of using another one.
- **Automatic review:** in those two modes, what Codex would ask you is decided by Codex itself, with a subagent that assesses the risk: it can allow it or deny it. It only applies if you choose the mode for that session (in “New session” or in Session options, Ctrl+Shift+O); “Continue here” with a session from another program starts by asking you, even if your Codex settings say otherwise. It doesn't give unlimited access. Each decision stays in the conversation and is announced; what it doesn't allow is also sent to you as a notification; and you can read all of them in Session permissions (Ctrl+Shift+M). If Codex doesn't accept it in that session, it warns you and asks you instead.
- **Permissions:** “Codex wants to run a command” or “… edit files” (“Allow once”, “Allow for this session” for files only, “Deny” and “Deny and stop the turn”) and “Codex requests additional permissions” (“Allow for this turn”, “Allow for this session” and “Deny”). Codex remembers “Allow for this session” for files and additional permissions until the session is closed: it doesn't show in Session permissions and isn't removed when you change mode.
- **“Allow ‘git commit’ with any arguments for this session”:** appears with a simple command. Ctrl+IA saves that rule and answers for you the next identical ones, only in the session's root folder and never with chained or redirected commands, or with variables or interpreters; with git it still asks if the command forces, deletes or goes to another folder or repository (a normal git push is included). Careful: if Codex was asking to leave its isolation, those commands will run with access to all your files and the Internet without asking you.
- **External tools:** “Allow once”, “Allow for this session”, “Always allow” (Codex saves it in its settings), “Deny” and “Cancel”. If one doesn't start or needs you to sign in, it tells you once with the command that fixes it (for example `codex mcp login github`). If it asks for something Ctrl+IA can't fill in, it only offers “Decline” or “Cancel”.
- **Subagents:** when a Codex subagent needs permission, the request reaches the session that launched it with the title “Request from a Codex subagent: …”, with its changes if it wants to edit files (before, it was denied without asking you). If the subagent finishes before you answer, the request is withdrawn on its own. Its subagents and background commands, with their output as it arrives, are in “Background activity” (Ctrl+Alt+A), where you can stop them one by one.
- **PowerShell:** if Codex runs the command inside PowerShell (for example `powershell.exe -Command "git status"`), “Allow … with any arguments” says so, and the rule only applies to that same PowerShell; the same command without PowerShell, or with another one, is asked about again. Only Windows PowerShell, PowerShell 7 and the Microsoft Store one are recognized, with a simple command inside.
- **Commands:** type just one of these in the reply box and send it with Ctrl+Enter (or choose it with Ctrl+/). They aren't sent to Codex as a message: Ctrl+IA does what they ask and tells you. `/compact` compacts the context (only when Codex isn't working; if you changed the model, the effort, the mode, the instructions or the folders, send a normal message first). `/plan` switches between Plan mode (proposes a plan before changing anything) and the default mode, from the next message on. `/memories on` and `/memories off` turn its memories on or off in this conversation. `/goal` tells you its goal for this conversation and what it has spent; `/goal pause` pauses it and `/goal clear` removes it (Ctrl+IA doesn't let a goal keep working on its own without going through your permissions). Ctrl+/ also shows the folder's Codex skills as `$nombre`; typing `$nombre` in the message hands it over.
- **Very long messages:** Codex doesn't accept more than 32,000 characters. If you type or paste a longer one, Ctrl+IA saves it in a file in its data\temp folder and asks Codex to read it as your message; the file is deleted when the reply ends (or the next time Ctrl+IA starts). In the conversation you see your full message. This can't be done over SSH: it's sent as is.
- **Session MCP servers** (Ctrl+Alt+M) also works with Codex: the status of each server; “Reconnect” reads its MCP settings again and reconnects all its servers; “Sign in” opens the page in the browser and Ctrl+IA tells you when it's done.
- **Session commands:** Codex has the same tools for viewing and organizing your sessions as Claude Code (see “Claude Code session commands”), with the same limits.
- **Conversations that no longer exist:** if Codex has deleted a conversation, when you write to it Ctrl+IA tells you “Codex no longer has this conversation; you can delete it from the list.” The list also includes the conversations from `codex exec` and from other providers, and search, the report and backups see all of them again: new versions of Codex save them in their databases, which Ctrl+IA reads without changing anything.
- If a conversation's model no longer exists, the error asks you to choose another one in Session options; when you continue it here, Ctrl+IA uses one from Codex's list, tells you and remembers it. If Codex works with fewer permissions than requested (for example, because Windows isolation isn't set up), it warns you once. If it isn't known whether it received a message added to the turn, the message stays marked “Unconfirmed” and isn't sent again, so a command isn't repeated.
- Ctrl+IA tells Codex, in every message, that here it doesn't have its built-in browser, the browser extension, computer use or Codex Cloud, and that there is no setting that turns them on: that way it doesn't send you looking for them and uses what it does have. If you reach the usage limit of your ChatGPT plan, Ctrl+IA finds out when it resets and sends your message again then (see “Sending, the queue and stopping”).

### Antigravity

Google's environment, the replacement for Gemini CLI for personal subscriptions. Ctrl+IA talks to **Antigravity CLI** (agy); Ctrl+Shift+G opens the folder in **Antigravity IDE** and Ctrl+O in its **desktop app**.

- **Models:** “Antigravity default” and the ones your Antigravity CLI announces (for example “Gemini 3.8 Flash (Medium)”). If it can't be asked, you get “Gemini Flash (fast)”, “Gemini Pro (most capable, slower)” and “Gemini Flash Lite (lightest)”, which only its versions earlier than 1.4.4 accept; if a session uses a model it no longer recognizes, Ctrl+IA tells you and continues with the default. **Effort:** “Default”, “Low”, “Medium” and “High”.
- **Modes:** “Review (recommended)” (edits the project files; terminal commands are denied except the allowed ones), “With my rules” (like “Review”, also applying the rules allowed in the session), “Isolated (sandbox)” (in an isolated environment that limits what it touches) and “No restrictions (dangerous)”. When you change the model, effort or mode, it reopens Antigravity before the next message without losing the conversation.
- **Allow and retry:** from Ctrl+IA, Antigravity can't ask you: it denies what isn't allowed and carries on. Ctrl+IA warns you of each denial (“Antigravity couldn't run git status because it needs permission…”); with Ctrl+Shift+A you see what it couldn't do and choose “Allow and retry”, “Don't allow” or, with external tools, “Allow the whole server and retry”. The rule is saved in the Antigravity CLI settings and applies to all your sessions, also outside Ctrl+IA.
- **Antigravity permission rules** (Tools, or “More actions…” in Installed agents): “Allowed rules” (Alt+L), “Add…” (Alt+A), “Remove” (Alt+R or Delete) and “Close”. They are saved right away. Types: “Run commands that start with…” (git allows all git commands), “… that match a regular expression…”, “Write to the folder or file…”, “Use the tools of an MCP server…” and “Rule written by hand”; “Explanation and example” says what it allows.
- It receives attachments by their path. “Continue here” continues the same Antigravity CLI conversation (not the ones from its app); if it can't find it, it starts a new one and warns you.

### Gemini CLI and other ACP agents

ACP is an open protocol that Ctrl+IA uses to talk to many agents. With them, the models and modes are the ones the agent itself announces, so before the first conversation you may see only “Agent default”; they have no effort setting. Some can't resume a conversation: when you open it again they start a new one and Ctrl+IA tells you.

- **Gemini CLI:** needs a business license (Gemini Code Assist) or a paid API key (Google AI Studio or Vertex AI); Ctrl+IA does pass it GEMINI_API_KEY, GOOGLE_API_KEY or the Vertex ones. Install Node.js, press “Install” in Installed agents and set up access (the GEMINI_API_KEY variable or “Sign in”). Its permissions are usually “Allow once”, “Always allow”, “Deny” and “Always deny”.
- **ACP adapters** (Preferences, Agents, “Show ACP adapters”, then restart): another, advanced way to use Claude Code and Codex (official) or Antigravity (community-made, experimental). They need Node.js.
- **Other known ACP agents** (“Show other known ACP agents”, then restart): OpenCode, Goose, GitHub Copilot CLI, Qwen Code, Kilo Code and Cline, with their account, their free models or Ollama. “Install” installs them with npm (Goose separately; its description says how), and it's a good idea to open them once in a console to sign in. Ctrl+IA doesn't pass them API keys.
- **Custom ACP agents** (Tools): in “Agent list” (Alt+A), Enter or F2 edits and Delete removes; “Add new...” (Alt+N) asks for “Name” (Alt+N), “Command that starts it” (Alt+C; for example, the path to its .exe and --acp; .cmd, .bat and .ps1 aren't accepted: for Node.js, the path to node.exe and the path to the .js) and “Folder to start it from (optional)” (Alt+F); paths with spaces go in quotes. “Remove” (Alt+R) asks first. Nothing is saved until “OK”, and it takes effect when you restart. There is a list of ACP agents at agentclientprotocol.com.

### Ollama

A free program that runs AI models on your computer. Ctrl+IA talks to them as it does with the agents, but **it's chat only**: it doesn't read or change files or run commands, so its mode is “Chat only (no tools)” and the folder is only for organizing. Everything stays on your computer and costs nothing, although small models are less capable. It's visible by default (you hide it in Preferences, Agents).

- **Install:** from ollama.com or “Install” in Installed agents; open it (it sits next to the clock) and download a model in a console, for example `ollama pull llama3.2`. Then press F5 in Installed agents, whose description says whether Ollama is running and which models you have.
- **Model:** the downloaded ones, with their size; “Default: the most recently downloaded model”. The ones “in the Ollama cloud” run on its servers with an Ollama account (`ollama signin`). The first reply takes a while as the model loads.
- **Effort:** “Model default”, “No reasoning” and “Reasoning” (qwen3, deepseek-r1) or low, medium and high reasoning (gpt-oss); if the model doesn't support it, it warns you.
- **Attachments:** text ones are copied into your message (if they are long, the beginning), in any common encoding: UTF-8, UTF-16 (Notepad's “Unicode”) and the Windows one with accents and ñ; images are understood only by models with vision (llava, gemma3, llama3.2-vision), up to 20 MB; PDF or Word files aren't.
- Ctrl+IA saves its conversations in data\ollama and passes it the last 400 messages; it sees an image only in the message you attach it to. Stop cuts it off right away; the queue and Send now work the same.
- **On another computer:** over SSH and encrypted (see the Ollama example in “Agents on another computer over SSH”) or on your network, by typing its address in Preferences, Agents (unencrypted). If you want an agent that works with files using Ollama models, use OpenCode, Goose or Cline.

## Agents on another computer over SSH

You can keep the agents and your projects on a Mac, a Linux or a Windows computer and use them from Ctrl+IA on Windows with your screen reader. Ctrl+IA connects over SSH (an encrypted connection built into Windows), starts the agent there and shows you the conversation like any other. The agent works on the other computer; Windows only shows and saves the conversation.

- **Stable:** Claude Code and Codex. **Experimental** (Ctrl+IA warns you when you create the session): Gemini CLI, Antigravity CLI, custom ACP agents and Ollama through a tunnel. The adapters and the other known ACP agents don't work over SSH (add them as custom agents).
- You need the Windows OpenSSH client (already installed; if it's missing, Settings, System, Optional features), the SSH server turned on on the other computer, the agent installed there and signed in, and an SSH key: Ctrl+IA never uses passwords.

### Preparing the other computer

1. **Turn on SSH.** On a Mac: System Settings, General, Sharing, “Remote Login” (below it you'll see your user and address, such as “ssh ana@192.168.1.40”). On Linux: `sudo apt install openssh-server` and `sudo systemctl enable --now ssh` (user: `whoami`; address: `hostname -I`). On Windows: Settings, System, Optional features, “OpenSSH Server”; then, in PowerShell as administrator, `Start-Service sshd` and `Set-Service sshd -StartupType Automatic` (user: `whoami`; address: `ipconfig`).
2. **Create your key on Windows** (in PowerShell): `ssh-keygen -t ed25519`, pressing Enter for the three questions (no passphrase; with one, you would have to load it with `ssh-add` every time you sign in to Windows).
3. **Copy it to the other computer** with this command in PowerShell (change the user and the address):

```
type $env:USERPROFILE\.ssh\id_ed25519.pub | ssh ana@192.168.1.40 "mkdir -p ~/.ssh && cat >> ~/.ssh/authorized_keys && chmod 700 ~/.ssh && chmod 600 ~/.ssh/authorized_keys"
```

The first time, type yes and your user's password on that computer (it's the only time). `ssh ana@192.168.1.40 echo hello` must answer “hello” without asking for a password.

If the other computer runs Windows, that command doesn't work: copy the contents of your id_ed25519.pub file (one line) on that Windows computer into C:\ProgramData\ssh\administrators_authorized_keys if your user there is an administrator, or into .ssh\authorized_keys in your user folder if it isn't.

### Adding and checking the computer

Tools, “SSH computers...”: “Computers” (Alt+C; Enter or F2 edits, Delete removes, F5 checks), “Add new...” (Alt+N), “Check (F5)” (Alt+K), “Open a console on the computer” (Alt+O), “Remove” (Alt+R), “Check results” (Alt+U) and “OK” or “Cancel”. Each computer has:

- “Name” (Alt+N), “Target” (Alt+T: user@address or a name from your .ssh\config), “Port” (Alt+P; 22) and “System of the other computer” (Alt+S; macOS, Linux or Windows).
- The paths of Claude Code, Codex, Gemini CLI and Antigravity CLI (Alt+C, O, G, I): empty if the agent answers to its name in the other computer's terminal; if not, its full path (`which claude` tells you).
- “Variables” (Alt+V): one per line, NAME=value, for that computer's agents. Ctrl+IA removes the paid keys of Claude Code and Codex there (it leaves Gemini's); don't type keys here.
- “Use this computer's Ollama through an SSH tunnel (experimental)” (Alt+U; only one computer can have it) and “Show this computer's existing sessions in the list” (Alt+L, checked).

F5 checks, line by line, the passwordless connection, each agent with its path and version, and whether Claude Code and Codex are signed in, with the solution to each problem (it can take more than a minute; the Claude test uses very little). “Open a console on the computer” opens a console that is already connected, so you can install the agents and sign in; when you finish, `exit`.

Then, in “New session”, choose the agent and the “Computer” (Alt+U), and type the folder on the other computer with forward slashes (/Users/ana/projects/web, /home/ana/web or ~/web); on a Windows computer, like C:\Users\ana\projects\web or ~\web. On Windows, Ctrl+IA starts the agents with PowerShell; everything else works the same. As on this computer, it never starts an npm .cmd launcher there (it would pass your messages through cmd.exe): it uses the .exe it calls or node with its script; if it can't find it, “Check” and the session ask you for the path to the .exe. “Browse” and the isolated copy aren't available.

### Installing the agents there

Everything is typed in the other computer's console (“Open a console on the computer”).

- **Claude Code (stable):** `curl -fsSL https://claude.ai/install.sh | bash`. To sign in on a Mac (the keychain is locked over SSH): type `claude` and, inside it, `/login`, open the address in the Windows browser and paste the code; or, sitting at the Mac, run `claude setup-token` and save the token there with `echo 'export CLAUDE_CODE_OAUTH_TOKEN=your-token' >> ~/.zshenv` and `chmod 600 ~/.zshenv`. On Linux, `claude` and `/login` are enough. To update it, `claude update`.
- **Codex (stable):** `npm install -g @openai/codex` (on a Mac, also `brew install codex`). To make it save the sign-in in a file, put `cli_auth_credentials_store = "file"` at the beginning of ~/.codex/config.toml (or create it with `mkdir -p ~/.codex && printf 'cli_auth_credentials_store = "file"\n' > ~/.codex/config.toml`). Sign in with `codex login --device-auth`, opening the address in Windows.
- **Gemini CLI (experimental):** `npm install -g @google/gemini-cli`; in the computer's “Variables”, `GEMINI_FORCE_FILE_STORAGE=true` and `GEMINI_CLI_TRUST_WORKSPACE=true`; sign in with `gemini` (the key is better kept in ~/.profile or ~/.zshenv).
- **Antigravity CLI (experimental):** install it as described at antigravity.google and sign in with `agy` (if it complains about the keychain on a Mac, run `security unlock-keychain` first). “Allow and retry” writes the rule on that computer, not on Windows.
- **Custom ACP agent (experimental):** on the other computer, the program name from its command is run, without the Windows path or extension (C:\…\opencode.exe acp becomes `opencode acp`). If it isn't found, add its folder to the PATH in ~/.zshenv or ~/.profile.
- **Ollama through a tunnel (experimental):** on a more powerful computer, `curl -fsSL https://ollama.com/install.sh | sh` and `ollama pull llama3.2`; check the Ollama box for that computer. All your Ollama sessions will go there through an encrypted tunnel, which Ctrl+IA opens when needed and closes when you exit.

### What changes in a session on another computer

- **Attachments:** Claude Code and ACP agents receive images; other files, and all files for Codex and Antigravity, aren't sent, and the message says so. Copy them beforehand with `scp` and tell the agent where they are.
- Opening the folder in File Explorer, in the editor, in Antigravity IDE or in the agent's app doesn't work (use “Open a console on the computer”). “What the agent knows about you”, “Agent settings”, “Installed agents” and Ctrl+/ are the Windows ones; files on the other computer are changed in its console.
- “Continue here” continues on the same computer. If the connection drops, the turn ends with an error: “Resend...”. If you remove a computer, its sessions stay in the list but can't be continued until you add another one with the same name.

### Sessions the other computer already has

Claude Code sessions (terminal and app) and Codex threads from the other computer appear in your list, with the computer in the Source (“Terminal on Studio Mac (SSH)”), in the Computer column, in Properties and in the “Only from this computer (Windows)” and “From other computers over SSH” views; the filter also finds them by the computer's name. Ctrl+IA reads them over SSH at startup, every half minute and with F5, brings only what changes and never makes the list wait; when you open one, it brings its messages and follows the new ones. They're read-only: writing or “Continue here” creates a copy on the same computer and folder. Ctrl+Shift+S doesn't search inside them, and sessions from Cowork, Antigravity and Gemini don't appear (for Claude, the 400 most recent). Hiding the Claude or Codex sessions from other programs in Preferences, History also hides them here. If the computer doesn't respond, it tells you once, shows the last thing it read and retries every two minutes. To stop reading a computer, uncheck its box in “SSH computers”.

### Security and SSH problems

Ctrl+IA only connects with your key, never asks for or saves passwords and never accepts a new computer's fingerprint on its own. Your messages travel encrypted and never go in the startup command. Common problems (F5 explains them):

- “The other computer doesn't accept your SSH key”: repeat step 3 and check the user in the target.
- “This is the first connection (or the computer's fingerprint has changed)”: open a console on the computer and type yes; if it changed for no reason, stop there.
- “The computer can't be found” (try the IP address), “refuses the connection” (turn on SSH) or “isn't responding” (turned on, awake and on the same network; a sleeping Mac doesn't respond, and in its settings you can keep it from sleeping).
- “‘claude’ can't be found on the other computer”: type its path or add it to the PATH (this often happens with nvm).
- Claude Code or Codex not signed in: see “Installing the agents there”.

## Usage, context and limits

The **context** is the agent's working memory (the conversation, the files it has read, the results of commands), measured in tokens. When it fills up, the agent summarizes it (compacts it) and may forget old details; a sound plays and Ctrl+IA tells you.

- The status bar shows the percentage used. Above 80%, Ctrl+IA alerts you once per session each time you open Ctrl+IA.
- **Ctrl+Shift+U** (“Usage and limits”): the context as a percentage and in tokens, the input and output of the last turn, the equivalent cost if the agent reports it (with a subscription you aren't charged extra): with Claude Code, the cost of the last reply and the total for the whole session; with other agents, the total and your account's limits. With Claude Code open, there's also “Where the context goes”: how much each part takes up (system instructions, tools, MCP servers, memory, messages...), including the parts loaded only when needed and the space reserved for compacting.
- If Claude Code starts spending **usage credits**, which are paid (when your plan has them turned on and the included usage runs out), Ctrl+IA tells you with an important alert, with a sound and a notification, once per session; with Fable, it also stops the turn (see “Claude Code”).
- When the Claude Code or Codex usage limit goes above 90%, Ctrl+IA alerts you with a low sound, and again every 5 points more. Both percentages are changed in Preferences, Announcements (0 turns the alert off).

**Tools, “Account usage limits...” (Ctrl+Shift+Y)** asks all at once, without sending messages or using quota, how much of each account's 5-hour and weekly limit you have used and when they reset, in a text with a heading per agent. With Claude it also tells you your usage credits: what you have left, what you've spent this month and your cap, or that you've run out:

- **Codex:** each limit and your plan (if it doesn't answer, the last data it saved, with its date). If your ChatGPT account has saved limit resets, it says so, for example “You have 2 saved Codex limit resets; the first one expires on 05/12/2026. They're used from chatgpt.com.”. Ctrl+IA only counts them: to use one, go to chatgpt.com.
- **Antigravity:** the same per model group (Gemini; Claude and GPT) and the weekly limits of some models. It needs Antigravity CLI 1.1.11 or later (if not, it asks you to run `agy update`).
- **Claude Code:** your plan (Pro, Max 5x, Max 20x, Ultra, Team...), the 5-hour session, the week and, if your plan has it, the limit of a specific model, each with its percentage and when it resets, and below, “What is using up your limit”: requests and sessions in the last 24 hours and 7 days, the weight of subagents and context, and which subagents and MCP servers use the most (translated into the interface language; whatever it doesn't recognize stays in English, and it says so).

Gemini CLI has a daily quota that can only be seen inside Gemini (/stats), and Ollama has no limits.

With Claude, the plan appears with its commercial name and the tier Claude Code reports, for example “Plan: Ultra (Max 20x)”; if no 5-hour window is running right now (the service doesn't report it until you use the agent again), it says so. The tips in “What is using up your limit” come translated, with the percentage of your usage they affect.

**Help, “About the agents' models”** asks each installed agent, without sending messages, which models it has, and shows them on a page with a heading per agent and another per model (with NVDA, 2 and 3 jump between them): the version behind each name, what it's for (what the agent says) and which effort levels it supports.

If you have a session open, “Context of the open session” also appears at the end: the percentage used, how many text units (tokens) have been used and how many are left, and the model. The same, with the session's cost and the limits the account reported during the conversation, is in Session, “Usage and limits” (Ctrl+Shift+U), without asking anything.

## What the agent knows about you

When they start, agents read some files with your instructions (how to work, project rules), and some keep their own memory. **Ctrl+Shift+K** shows them, first those of the session's agent (with no session, those of the default agent), including those that don't exist yet:

- **Claude:** global CLAUDE.md, its settings, agents, skills and commands; in the project, CLAUDE.md, CLAUDE.local.md and the .claude folder; and its automatic memory.
- **Codex:** global AGENTS.md, its settings, its skills, its saved commands, the AGENTS.override.md files and its memory (the memories folder, without the summaries of past conversations); in the project, AGENTS.md and the skills in .agents.
- **Antigravity and Gemini:** global GEMINI.md and the Antigravity CLI settings; in the project, GEMINI.md, AGENTS.md and the skills in .agents.

In “Instruction and memory files” (Alt+I), with file, agent, scope (“Global” or “Project”), whether it exists, when it was modified and path: “View” (Alt+V or Enter), “Edit” (Alt+E, in your editor), “Open folder” (Alt+F), “Create” (Alt+R, for an instruction file that doesn't exist yet; the memory is created by the agent) and “Close” (Alt+C). The context menu adds “Copy path” and “Sort by” (by agent, most recent, oldest or by name), which is remembered. Also:

- **Edit here (F2):** opens the file in a text box inside Ctrl+IA. Ctrl+S saves. Before saving, the file is copied as it was to Ctrl+IA's data\backups\agentes folder (the last 20 copies of each file are kept). If the agent has changed the file while you were editing it, Ctrl+IA asks you before replacing it. A JSON or TOML settings file with errors isn't saved. When you close with Escape, if there are unsaved changes, it asks whether to save them. Files larger than 1 MB or not in UTF-8 open in your editor.
- **Add a Claude Code memory:** type a name, a one-line description, the type (about you, how you want it to work, about the project or where to find information) and the text. It's saved in the Claude Code memory of the session's folder and noted in its index, MEMORY.md, the way Claude Code itself does it. It's only available if you opened the window from a session with a folder.
- **Delete this memory (Delete):** deletes a note from Claude Code's memory and its line in the index, after asking; a copy is saved first in data\backups\agentes. The MEMORY.md index isn't deleted from here.
- **Create a subagent:** choose Claude Code or Codex, type a name (lowercase letters without accents, numbers and hyphens), when to use it, its instructions and, only in Claude Code, the tools it can use, separated by commas (empty: all). It's created in your .claude\agents or .codex\agents folder and works in all your projects. If there's already one with that name, it isn't touched.

Ctrl+IA never replaces an existing file when creating one.

## Agent settings

Each agent keeps its options (initial model, permissions, its screen reader mode, the days it keeps conversations and many more) in a file that applies in the terminal, in its app and in Ctrl+IA. Tools, “Agent settings...” (**Ctrl+Shift+W**) changes them in an accessible list, with an explanation of each one and without the risk of breaking the file.

- **Files:** Claude Code, its settings.json with three scopes: “Your user (all folders)”, “Project, shared” (goes with the repository) and “Project, only you” (overrides the shared one). Codex, config.toml for your user or for a trusted project. Gemini CLI, settings.json for your user or for a trusted project. Antigravity CLI, your user's settings.json (the IDE and the app are configured in their own window).
- **The window:** “Agent” (Alt+A; at first, the session's agent, or Claude Code), “Scope” (Alt+P), “Project folder” (Alt+J) with “Browse...” (Alt+B), “File” (Alt+I: path, whether it exists or has an error, and a note), “Category” (Alt+T), “Filter” (Alt+F) and “Options” (Alt+O): each option with its value, category and key. “Not set” tells you the value the agent uses if you don't set it; “(caution)” marks the ones worth thinking about; unknown keys appear in “Other keys in the file”.
- **In the list:** Enter changes the option in a box with its explanation; Space turns yes-or-no options on or off; Delete removes the value; Ctrl+H opens the explanation; Ctrl+S saves. Buttons “Change...” (Alt+C), “Remove the value” (Alt+R), “Save” (Alt+V), “Open in the editor” (Alt+E, with the program associated in Windows), “Documentation” (Alt+D) and “Close” (Alt+L or Escape). In lists and environment variables: Insert or “New...” adds, F2 changes, Delete removes and, in lists, Alt+Up Arrow and Alt+Down Arrow move items. Variables are written NAME=value.
- **No worries:** nothing is written until “Save” (changed options say “not saved”, and Ctrl+IA asks when you close or change agent, scope or folder); risky changes are confirmed (“No” by default); everything you don't touch is preserved, including Codex comments (its trusted projects, MCP servers, plugins and providers aren't listed: they're changed in the editor); before writing, a copy is saved in data\backups\agentes (the last 20 per file name); and if the file has an error, Ctrl+IA doesn't touch it and tells you which error.

**The initial permission mode.** “New session” suggests the mode set in the agent's settings for that folder: with Claude Code, “Initial permission mode” (“Project, only you” takes priority, then the shared one and then your user; “Automatic” and “Bypass permissions” only work from your user); with Codex, “Sandbox”, “When it asks for permission” and “Who reviews approvals” (“Read-only”, “Full access” or “Never” suggest their modes, with automatic review for those that support it; if they say nothing, “Work in the project folder”); with Gemini, the mode your last conversation opened with; with Antigravity, “Running commands and tools”. What you choose in “New session” applies only to that session.

**To use the agents in a terminal with your screen reader** (they change nothing in Ctrl+IA): in Claude Code, “Screen reader mode in the terminal” and “Reduce animations”; in Gemini, “Screen reader mode”, and “Phrases while it thinks” turned off; in Codex, “Animations” turned off and “Raw output” turned on; in Antigravity CLI, “Progress animation” turned off.

## Alerts, speech, sounds and notifications

Ctrl+IA speaks through your screen reader or, without one, with its own voice, waiting a little so as not to talk over the screen reader (“Announcement delay”). There are **announcements** (such as “Sent” or the agent's reply) and **important alerts** (errors, agent requests, context and limits), which, depending on Preferences, Announcements, are spoken, shown in a box or both. Nothing exists only as speech: alerts go to the braille display (also with speech muted), the status bar shows the latest one, **Ctrl+Shift+R** repeats it and **Ctrl+Shift+H** opens the history of the last 200, with their time.

- **What is read from replies** (Preferences, Announcements): “Full” (the reply when it arrives, the default), “Summary” (only “Claude has replied in ‘My project’”) or “Silent” (only important alerts and what you ask for). For sessions you don't have open, it only says that they have replied, unless “Read replies from all sessions” is on.
- **Ctrl+Shift+V** mutes Ctrl+IA's own speech (also for Right Arrow, Ctrl+H and Alt+4); your screen reader keeps working and alerts stay in braille. Without a screen reader, the **Control** key stops whatever the Windows voice is saying, as a screen reader does.
- **Replies are read without formatting marks:** without the hash signs of headings, the asterisks of bold text, the dashes of lists or the addresses of links, and each table row with its cells separated by commas. The message doesn't change: press Enter to see all of it. With “Code blocks, when reading replies: Announced as ‘Code block’”, the code is replaced by “Code block.”. Both are in Preferences, Announcements.
- **Read the reply sentence by sentence as it arrives** (Preferences, Announcements, off by default): you hear the first sentences of a long reply almost immediately. A sentence is spoken when it's complete (never half a word or half a number) and a code block, when it closes; whatever is left is spoken at the end. When you stop the agent, what was missing is no longer spoken.
- **What you dictate:** with Windows dictation (Windows+H) in the reply box, the screen reader doesn't say what is being typed. Ctrl+IA reads it when you stop dictating for a second and a half. What you type or paste isn't read back. It's turned off in Preferences, Announcements.
- **If the screen reader restarts** (for example JAWS), Ctrl+IA reconnects to it on its own and repeats what couldn't be said.
- **Using Ctrl+IA silently, without a screen reader:** if you can see the screen, uncheck “Speak with the Windows voice when there is no screen reader” (Alt+W) in Preferences, Announcements. It's remembered and applies immediately, also at startup. Replies and alerts stay on screen; important alerts and Ctrl+H help appear in a box. If one day you start a screen reader, Ctrl+IA speaks through it, and “Read aloud” still plays because you ask for it.
- **Sounds:** new session, message sent, the agent uses a tool or changes a file (these two off by default), finishes replying, another session finishes (softer), needs you, error, stopped, compaction, usage limit, the agent is still working (a soft heartbeat every 10 seconds, which doesn't play if it's waiting for you or right after another sound), agent service problem (it's overloaded and retrying) and a subagent or background command starts or finishes, plus a soft tap when you reach the beginning or end of a list (with Up Arrow or Home on the first row, or with Down Arrow or End on the last one, also with the numeric keypad arrows; it plays once per key press, even if you hold the key down, and not in an empty list). A sound never replaces text. **F9** turns them all on or off. Tools, “Sounds...”: the “Sounds” list (Alt+S), where Space turns each one on or off and Enter (or “Play”, Alt+P) tries it even if it's off; Ctrl+A and Ctrl+Shift+A, all or none; each one says whether it plays “from Ctrl+IA”, “custom” or “no file”. It's saved when you press OK.
- **Your own sounds:** “Open the custom sounds folder” (Alt+C), copy WAV files there named nueva, enviado, herramienta, archivo, respuesta, segundo_plano, permiso, error, detenido, compactado, limite, trabajando, servicio, tarea_inicio, tarea_fin or fin_lista (.wav) and choose the “Custom” scheme in Preferences, Sounds. Missing ones sound as usual. Ctrl+IA's volume applies to 16-bit WAV files.
- **Importing a sound pack:** if someone gives you their sounds in a ZIP, press “Import a sound pack...” (Alt+I, also in the list's menu) and choose it. Ctrl+IA copies to your custom folder the WAV files named like a sound (whether or not they're in subfolders), tells you which ones it installed and which ones it didn't use, and offers to switch to the “Custom” scheme. It replaces only those sounds; the rest of your folder doesn't change.
- **Windows notifications,** when Ctrl+IA isn't the active window: “When finished and when an agent needs you”, “Only when an agent needs you” (the default) or “Never”. Except with “Never”, errors and PR changes are notified too. Alerts that an agent sends you with the Ctrl+IA tool are always notified. Clicking a notification takes you to the session that sent it.

## Preferences

Ctrl+, or Tools, “Preferences...”. Nine pages, which you switch with Ctrl+Tab and Ctrl+Shift+Tab. Ctrl+H explains the focused option. Buttons “Reset to defaults” (Alt+R; all pages, after asking, but it doesn't save until “OK” or “Apply”), “OK” (Alt+O, also Enter), “Cancel” (Alt+C or Escape; it doesn't undo what has already been applied) and “Apply” (Alt+P). If a value isn't valid, Ctrl+IA takes you to it without saving anything. Unless stated otherwise, everything applies immediately or from the next message.

### General

- “Interface language” (Alt+I): “Automatic” (the default), “Spanish” or “English”. Applies after restarting. “Automatic” uses the Windows language: English if Windows is in English and Spanish with any other language. All of Ctrl+IA changes language:
  - The menus, the dialogs, the alerts, what the speech says and the messages Ctrl+IA gives you about the agents (errors, permissions, limits...).
  - The user guide (F1), the keyboard shortcut list (Ctrl+F1) and the version's what's new.
  - What Ctrl+IA tells the agent: the instructions it adds to the conversation and the explanation of its own tools are in the chosen language, so that the agent answers you in that language. What you write reaches it as is.
  - The actions and changes shown in the message list (“Run command: …”, “File modified: …”, “Result:”) appear translated, also in the conversations you had before. What the agent said, the commands, the paths and the output of each command stay as they were.
- “Confirm before exiting” (Alt+F), on. “Minimize to the system tray” (Alt+M), off. “Announce startup” (Alt+S), on. “Open the last session at startup” (Alt+L), on.
- “Check for updates automatically” (Alt+U), on. Applies after restarting.
- “Warn on exit if there is unsent text” (Alt+X), on.
- “Projects base folder” (Alt+J): the folder where you keep your projects. In “New session”, it's enough to type a project's name and it's looked for inside that folder. Empty: you have to type the full path or press Browse.

### Agents

- “Default agent” (Alt+G): Claude Code (it changes on its own when you create a session with another one).
- “Default working folder” (Alt+W) and “Browse...” (Alt+B): suggested if there isn't a recent one.
- “Code editor (program path)” (Alt+E): for opening the folder in the editor, Ctrl+E in the lists and editing instructions and SKILL.md. Empty: Visual Studio Code if it's installed (to edit a file, the editor Windows has associated, or Notepad).
- “Show ACP adapters (advanced)” (Alt+D) and “Show other known ACP agents (OpenCode, Goose, Copilot, Command Code...)” (Alt+N), off. Applies after restarting. Command Code is installed with npm and you sign in with `command-code login`, with your Command Code account.
- “Save restore points before each message” (Alt+S), on: see “Undo file changes”.
- “Show Ollama (local models, chat only)” (Alt+A), on, after restarting. “Ollama server address” (Alt+V): empty uses OLLAMA_HOST or your computer; an SSH computer with Ollama checked takes priority over it.
- “Let Claude keep a task list” (Alt+L), on: with all models (Claude Code 2.1.233 or later).
- “Wait for Claude's MCP tools to connect before each message” (Alt+T), on: this way Claude doesn't say they're disconnected or that it doesn't have them, although it takes a bit longer to begin when it starts up.
- “Maximum time to connect each Claude MCP tool” (Alt+X): 10 or 30 seconds (the default), 1, 2 or 5 minutes. Raise it if a server that uses npx, uvx or Docker is slow to start; a stuck server delays startup up to that time.
- “Let Claude use Chrome (Claude in Chrome)” (Alt+U), on: see “Claude Code”.
- “Put the next message Claude suggests in the reply box”, off: see “Messages suggested by Claude”.
- “Stop Claude when it starts spending usage credits”, off; with Fable it always stops: see “Claude Code”.
- “Claude Code remote control when each session starts”: “As Claude Code says” (default), “Always” or “Never”: see “Claude Code”.
- “Resend the message when the usage limit resets”, on: see “Sending, the queue and stopping”.
- “Keep Claude Code open between messages” (Alt+K): “No: start it for every message”, 5, 15 (the default) or 30 minutes or 1 hour. It replies sooner because it doesn't start again; each open session takes up some memory. It restarts on its own, without losing the conversation, if you change the model, the effort, the style, the catalog skills or these options, or if you remove permissions.
- “Treat a question the agent writes at the end of its reply as a question”, on: see “When it asks you for something”.
- “Ask Claude to ask questions with its question tool”, off: Claude is told to ask you with its dialog (options to choose with Ctrl+Shift+A) instead of writing the question.
- “Let Codex ask with its tool outside Plan mode too (experimental)”, off. It's a feature Codex is still developing. Applies after restarting.
- “Let Codex commands use the Internet without leaving the folder”, off: see “Codex”. Applies from the next message.
- “Allow Claude to use an API key (may cost money)”, off. Applies after restarting.
- “Give agents the Ctrl+IA tools (notify you, mark the session as finished, rename it)” (Alt+I), on; it also gives Claude Code the session commands; it applies when each session's agent starts again.

### History

On: “Show Claude Code sessions from other programs” (Alt+L), “Show Codex conversations” (Alt+D), “Show Antigravity conversations (app and CLI)” (Alt+N), “Show chats from the Ollama app” (Alt+A) and “Follow other programs' sessions live” (Alt+V). Off: “When continuing another program's session, keep using the original instead of copying it” (Alt+K; see “Continue here”), “Also show hidden sessions” (Alt+H) and “… archived sessions” (Alt+I).

“Save a copy of Claude Code conversations in Ctrl+IA” (Alt+S), on (see “Sessions from other programs”); when it's off, nothing more is copied and what has already been kept stays there. “How long each agent keeps them” (Alt+E) is a read-only text: the days Claude Code keeps them according to its settings and what each agent does, and how many conversations Ctrl+IA has kept and how much space they take up.

### Messages

“Show agent actions (tools)” (Alt+T), on, like Ctrl+T. “Save and show reasoning” (Alt+W), off. “Open messages with formatting” (Alt+F), on. “Messages loaded when opening a session” (Alt+M): the last 50, 100 (the default), 250 or 500, or all. “How changed lines in a file are read” (Alt+G): “With words” (“Line 12, added: …”, the default), “With short words” (“Plus 12”), “With + and − signs”, as in Git, or “With signs and each line next to its replacement”: the same, but the removed line is followed by the one that replaces it, marked with !- and !+, and lines without a pair keep their sign (the signs are only heard if your screen reader reads that punctuation).

### List reading

- When moving left and right, “say the row number” (Alt+N), “say the column name” (Alt+L) and “say the cell contents” (Alt+T), on.
- Which columns are read when moving up and down, in four buttons that open a checkbox list (Space; Alt+Up Arrow and Alt+Down Arrow to reorder; “Reset”; “Example of what will be read”, Alt+E): session list (Alt+S), messages (Alt+M; also “Number”), groups (Alt+G; name, sessions, description, agent and folder) and sessions in a group (Alt+U).
- “Say ‘Favorite’ before the title” (Alt+F) and “Add ‘new reply’ to the status” (Alt+A), on. “Date format” (Alt+D): “Relative” (the default) or “Full, with date and time”.
- “Show each message's indicators” (Alt+I) and each one individually, all on: questions, permissions and plans, “Failed”, “Stopped”, “Unconfirmed” (also says “Not delivered”), attachments, code blocks (Alt+B), links, changed files, “Long” (more than 1500 characters) and “Favorite”.
- “Say when a view or a group is empty” (Alt+V), on.

### Announcements

- “What is read from replies” (Alt+D): “Full”. “Read replies from all sessions” (Alt+A), off.
- “Announce each agent action (tools)” (Alt+T), “Announce progress of the agent's task list” (Alt+G) and “Read my own messages when sending them” (Alt+E, up to 300 characters), off.
- “Read the reply sentence by sentence while the agent writes it” (Alt+S), off.
- “Strip formatting marks when reading replies” (Alt+M), on. “Code blocks, when reading replies”: “Read aloud” (the default) or “Announced as ‘Code block’”.
- “Read back what you dictate or what is inserted all at once in the reply box” and “Announce when a subagent or background command starts and finishes”, on.
- “Important alerts” (Alt+I): “By speech” (the default), “In a message box” or “Both”.
- “Speak with the Windows voice when there is no screen reader” (Alt+W), on. Uncheck it to use Ctrl+IA without speech if you can see the screen; it doesn't affect your screen reader.
- “Also send alerts to the braille display” (Alt+B), “Keep showing alerts in braille when speech is muted” (Alt+K) and “Show the latest alert in the status bar” (Alt+H), on.
- “Fun words in the status bar while the agent writes” (Alt+Z), off.
- “Announcement delay (milliseconds)” (Alt+L): from 0 to 600; 120.
- “Alert when context exceeds (percent)” (Alt+X): 80. “Alert when the usage limit exceeds (percent)” (Alt+U): 90. 0 turns it off.
- “Alert when a session's PR checks fail or pass” (Alt+F), on.
- “Windows notifications” (Alt+N): “Only when an agent needs you”.

### Sounds

“Sounds on” (Alt+S, like F9), “Sound scheme” (Alt+H: “Ctrl+IA” or “Custom (custom sounds folder)”), “Sound volume (percent)” (Alt+V; 100; 0 mutes them) and a checkbox per sound: creating a session (Alt+N), sending (Alt+G), tool (Alt+L), file change (Alt+I), finishes replying (Alt+D), another session finishes (Alt+B), needs you (Alt+M), errors (Alt+E), stopped (Alt+T), compaction (Alt+U), usage limit (Alt+W), while the agent works (Alt+K) with “Seconds between two ‘working’ heartbeats” (5, 10 by default, 15, 20, 30 or 60), service problem, a subagent or background command starts (Alt+A) and finishes. All on except tool and file change. The sound for reaching the beginning or end of a list is turned on or off in Tools, “Sounds...”.

### Window

“Show the session list” (Alt+S), on; “Reading pane for the selected message” (Alt+L), off; “Space allocation” (Alt+A): “Balanced”; “Highlight the area that has focus” (Alt+H), on (all four are also in View, “Window layout”); and “Color theme” (Alt+T): “Light” (the default), “Dark” or “Same as Windows”, across the whole application, with high contrast colors if Windows uses them. The theme applies after restarting.

### Advanced

“Log detail level” (Alt+L): “Normal” (the default), “Debug” (only if you're asked for it to investigate a bug), “Warnings only” or “Errors only”. Applies after restarting.

## Help inside the program

- **F1** opens this guide, **Ctrl+F1** the keyboard shortcut list, and Help, “What's new in this version”, the changes in each version. After an update, Ctrl+IA shows you the new changes once. All three appear in the interface language (see “General”).
- **Ctrl+H** says the name of the focused control and what it's for.

The user guide, the keyboard shortcuts, what's new, messages and properties open in a viewer that doesn't block the main window, in two ways:

- **As a page** (needs the Windows Edge engine): real headings, lists and tables; with NVDA or JAWS, H and Shift+H jump between headings, 1 to 3 by level, T between tables and L between lists. Links open in the browser. If the page stops responding, the viewer switches on its own to “As text” and tells you (see “The message viewer”).
- **As text:** “Sections” (Alt+S), with the headings, and “Contents” (Alt+O); Enter on a section jumps to it, and its menu has “Go to the section” and “Copy the title”. Properties, usage, the alert history, SKILL.md files and what you open from the lists always open this way.

In both: “Find...” (Alt+F or Ctrl+F; it wraps around at the end), “Find next” (Alt+X or F3) and “Close” (Alt+C or Escape).

### Reporting a bug

Help, “Report a bug...” prepares a report for the author. The box opens immediately and the program details arrive in a few seconds; it tells you when they're ready.

- **Bug summary** (Alt+S): one sentence; it's the title of the issue.
- **What happened** (Alt+W): with the exact text of the error, if there is one.
- **What you expected to happen** (Alt+E) and **Steps to reproduce** (Alt+R): optional, but they help a lot.
- **What will be included** (Alt+I): the report exactly as it will be sent, read-only, which changes as you type. Read it before sending it.
- **Copy** (Alt+C): puts the whole report on the clipboard.
- **Open an issue on GitHub** (Alt+O): copies it and opens in the browser the page for a new issue with the report filled in. **Nothing is published until you submit it there yourself,** and you need a GitHub account. If the report is very long, it doesn't fit and comes out cut short, and the page itself says so: paste the report you have copied over it.
- **Close** (Alt+L or Escape): closes without sending anything.

**What it includes:** the version of Ctrl+IA, Windows, Python and wxPython, and the screen reader you have open; for each agent, its version, whether it's signed in and how it's installed; how many sessions there are for each agent and source; and, if you have a session open, the name, status and failure reason of its MCP servers.

**What it never includes:** your account for any agent, your paths, your session titles, your messages, or the command or address of MCP servers, because they can contain keys. Custom ACP agents appear without their name. Your Windows account name is removed from the paths in what you type, and so are the passwords Ctrl+IA recognizes, but GitHub issues are public: don't write anything private.

## Privacy and data

Ctrl+IA has no servers for your data. Your messages are sent by the agent to its company (Anthropic, OpenAI, Google or the ACP agent's company), just as from its own program; with Ollama they don't leave your computer (except with a model in its cloud or an Ollama on another computer), and over SSH they travel encrypted to the other computer. Ctrl+IA only contacts its update server and GitHub to find out whether there's a new version (this can be turned off) and doesn't save passwords or credentials: each agent manages its own sign-in and SSH uses your key. When writing the logs, it removes the keys and sensitive data it recognizes.

Everything is in the data folder, next to CtrlIA.exe (Tools, “Open the data folder”):

- **config:** your settings (including the list of SSH computers, the what's-new notes you've seen and the skipped version).
- **db:** your sessions, messages, templates, groups, favorites, skill catalog, imported sessions and marks.
- **cache:** the restore points for undoing changes, the sessions read from SSH computers and what Ctrl+IA prepares for the agents. Deleting it loses the restore points.
- **skills:** the skills you create in the manager.
- **conservadas:** the copies of Claude Code conversations (see “Sessions from other programs”).
- **backups:** a copy of the database before each update that changes its format (the last 10) and the copies of the agents' settings files.
- **logs:** the logs. **diagnostico:** the diagnostic packages. **ollama:** the conversations with Ollama. **temp:** temporary files, such as pasted images. **sounds:** the sounds (and **sounds\propios**, yours).
- **docs, bin, locales, icons, skills_ejemplo and plugins** belong to the program.

If the settings get damaged, Ctrl+IA goes back to their previous copy; if the database gets damaged, to its last copy, which may be old or may not exist. Make backups (see “Backups”) or copy the data folder from time to time. Sessions from other programs are read each time without modifying them; for Claude Code sessions, Ctrl+IA also keeps a copy (see “Sessions from other programs”).

## Troubleshooting

- **The agent can't be found:** in Installed agents, read its “Description”, press “Install”, follow the console, close it and press F5; if it still doesn't appear, restart Ctrl+IA.
- **You're not signed in** (“Not signed in”, or the agent says the session has expired): “Sign in” in Installed agents.
- **Old version** of the agent (it tells you, or fails at startup): update it (Claude Code, `claude update`; the others, “Install” again or their updater) and press F5.
- **Antigravity denies actions:** that's normal from Ctrl+IA. Use Ctrl+Shift+A and “Allow and retry”, or add rules in “Antigravity permission rules”, or change its mode.
- **Codex doesn't modify files:** check with Ctrl+Shift+O that the mode isn't “Read-only”. If its isolated environment fails, update Codex; as a last resort, “Full access to the computer”, only with a backup.
- **Claude says it doesn't have an MCP tool or that it has disconnected, and it works with Codex:** press Ctrl+Alt+M and look at its status and reason. “Connecting” or “didn't answer in time”: it starts slowly; raise “Maximum time to connect each Claude MCP tool” in Preferences, Agents. “Its program closes on startup”: try the command from “Details” in a console, because a variable, a key or the program itself is usually missing. “Needs you to sign in”: Ctrl+L. Each agent has its own list of servers, so having one in Codex doesn't give it to Claude: check with `claude mcp list` in a console, in the same folder.
- **Claude stops because of an API key:** your computer has an Anthropic key. Sign in with your subscription or allow pay-as-you-go in Preferences, Agents.
- **Gemini CLI doesn't work with your Google account:** it needs a business license or a paid API key; with a personal subscription, use Antigravity.
- **Ollama doesn't respond:** “Can't connect to Ollama”: open it (or `ollama serve`), or check its address or the SSH computer. “There are no models installed”: `ollama pull` and the name, and F5. If it's slow to start, it's loading the model.
- **An agent on another computer doesn't work:** “SSH computers”, choose the computer and press F5 (see “Security and SSH problems”).
- **I can't hear speech or sounds:** check that you haven't muted speech (Ctrl+Shift+V), that “What is read from replies” isn't set to “Silent”, that your screen reader isn't in sleep mode, F9, Ctrl+IA's and Windows' volume and each sound's checkbox. If the speech talks over the screen reader, raise the delay.
- **“Claude Code no longer has this session's conversation”:** a Ctrl+IA session has gone unused for so long that Claude Code deleted its conversation, so it can't pick it up again. Your messages are still here. Ctrl+IA asks whether you want to continue with the context: the agent starts a new conversation, your next message carries what was saved in the session (trimmed if it's very long) and whatever didn't get through goes back to the reply box. Review it and send it; it's never sent on its own. If you don't want it to happen again, raise “Days conversations are kept” in “Agent settings”.
- **A backup fails:** if the folder doesn't exist, connect the drive or choose another one in “Schedule backups...”. “The backup is incomplete”: a file was locked or was deleted while being copied; the backup's manifest says which one. “The passphrase is incorrect”: there's no way to recover it.
- **A session can't be written to:** “read-only session” means it's from another program or imported (when you send, it offers to continue it); “open or create a session first”: Enter on one or Ctrl+N.
- **The list doesn't show what you expect:** check the active view (the list's name tells you) and choose “All”, clear the filter with Escape, look in “Finished”, check Preferences, History and press F5.
- **Claude sessions missing after reinstalling Ctrl+IA or the Claude app:** their conversations are still on disk. Tools, “Recover Claude Code sessions...” (see “Recovering Claude Code sessions”).
- **The program doesn't start:** extract the whole ZIP (don't run it from inside the ZIP) and check that the data folder is writable; the reason is in data\logs\arranque_fallido.log. If you went back to an earlier version, the database from a newer version won't let it start.
- **“Unexpected error”:** the box explains what happened in “What happened” (Alt+W), with “Copy details” (Alt+C), “Open the log folder” (Alt+L) and “OK” (Alt+O). The program keeps working.
- **To ask for help:** Help, “Report a bug...” (see “Reporting a bug”). If you're asked for more data, Tools, “Create a diagnostic package...” prepares a ZIP with the logs from the last three runs and data about the system, your agents and how many sessions you have (without your messages, sessions, settings or keys) and opens its folder. Attach it to your support message.
- **The logs** are in data\logs (Tools, “Open the log folder”): incidencias.log (only warnings and errors, the first one worth looking at), one for each time you opened Ctrl+IA (the last 10), arranque_fallido.log, fallo_nativo.log, actualizacion.log and the no_controladas folder (serious failures; this one isn't included in the diagnostic package).

## Glossary

- **Agent:** an AI program that converses and also reads and modifies your project's files and runs commands, such as Claude Code or Codex.
- **Session:** a conversation with an agent in a working folder. **Turn:** what the agent does from the moment you write to it until it finishes replying.
- **Model:** the AI “brain” the agent uses. **Effort:** how much it thinks before replying. **Permission mode:** what it can do without asking you.
- **Context:** the agent's working memory, with a maximum size. **Token:** the unit text is measured in, a few letters long. **Compact:** summarize the conversation to free up context.
- **Usage limit:** how much your plan lets you use the agent over a period of time (5 hours, a week); when it resets, you have all of it again. **Usage credits:** what is charged separately when you go beyond what your Claude plan includes.
- **Slash command:** a command for the agent that starts with a slash, such as /compact. **Skill:** a folder with a SKILL.md, the instructions the agent follows for a specific task.
- **PR (pull request):** a proposal of changes on GitHub. **Checks (CI):** the automatic tests GitHub runs on a PR.
- **Isolated copy (worktree):** a separate copy of your git repository, with its own branch. **Restore point:** the snapshot of the files that Ctrl+IA saves before each message.
- **MCP:** a protocol that lets agents use external tools and services. **ACP:** an open protocol that lets a program like Ctrl+IA converse with agents.
- **SSH:** an encrypted way to connect to another computer. **SSH key:** the pair of files that identifies you (the public part is copied to the other computer). **SSH tunnel:** an encrypted path between Windows and a program on the other computer, such as Ollama.
- **CLI:** a console program. **IDE:** a code editor with programming tools.
