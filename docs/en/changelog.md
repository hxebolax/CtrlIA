# What's new in Ctrl+IA

Each version has its own section, from newest to oldest. Changes are described in the words of the people who use the program: what you can do and where.

## Version 1.8.5 - 2026-12-20

### New

- Tools, “Recover Claude Code sessions...”: finds the Claude Code conversations that are on your disk but don't appear in the list and lets you recover them. They are the ones you created in Ctrl+IA if you lost its data folder (when deleting Ctrl+IA and downloading it again, for example), those of other programs and those of the Claude app that the app no longer shows (deleted in it or lost when reinstalling it). You check them and choose “Recover them in Ctrl+IA”, which turns them into Ctrl+IA sessions with the same conversation and all their messages, or “Open them in the Claude app”, which makes the app import them again. It also looks at your SSH computers.
- Organize, “Hide several sessions...” and “Delete several Ctrl+IA sessions...”: you check several sessions in a checkbox list, with their source and folder, and hide or delete them at once. In the context menu, “Check those with no folder or whose folder no longer exists” checks them all in one go. Ideal for cleaning up the list and starting from scratch.
- F5 says how many sessions are visible, how many need you and how many are working; with a view, categories or a filter, which ones and how many of all.
- View, “Go to the open session in the list” (Alt+Shift+1): takes you to the session list, right onto the one you have open.
- In Preferences, Ctrl+1 to Ctrl+9 go straight to each tab.
- In the agent's checkbox questions you can answer without checking any: the agent receives “None of these”.
- The manual explains how to pick up what you did in the Claude Code terminal, like with `/resume`.

### Fixes

- A turn you stop with Control+period no longer moves the session up the list or marks it as having a new reply.
- If Codex takes more than 20 seconds to stop, Ctrl+IA tells you so you can ask it again.
- If you choose “Other answer” in an agent's question and leave its box empty, Ctrl+IA tells you and takes you to it, instead of sending the answer without it.
- The notices for queued messages and sessions matching the filter now use the singular correctly (“1 session matches”).

## Version 1.8.4 - 2026-12-18

### New

- “New session”, with Claude Code, has the “Also use it from your phone or claude.ai (Remote Control)” checkbox: Ctrl+IA starts Claude Code as soon as the session is created, even if you don't write anything, turns Remote Control on and tells you its address, so you can use it right away from the Claude mobile app or claude.ai, with the folder, model, effort and permissions you chose. It stays online for the time set in Preferences, Agents.
- “New session in the Claude app” has the same checkbox for “How to start it: With Ctrl+IA”: the Claude app receives the session with Remote Control already on.

## Version 1.8.3 - 2026-12-18

### New

- View, “Filter sessions by category” (Ctrl+Alt+Shift+V): a checkbox list per agent, status, origin, computer and group, which combine; it says how many sessions would be shown, adds to “Show” and to the text filter, and is remembered.
- In the message list, 1, 2, 3 and 4 jump to your next message, the agent's next reply, the next action and the next notice or error; with Shift, to the previous one.
- Help, “About the agents' models”: the models of each installed agent, the version behind each name, what each one is for and which effort levels it supports, on a page with headings. In “New session” and “Session options”, Ctrl+H on “Model” explains the chosen one.
- With Remote Control, Claude Code stays online after each answer (3 hours by default, in Preferences, Agents) so you can write to it from claude.ai or your phone, with a maximum number of sessions online at once. Control+period in a stopped session that is still online disconnects it.
- “Run as a Claude Code agent” in “New session”: the whole session is one of your Claude Code agents, your plugins' or its own.
- From the session list, “Open in the Claude app with options” (Ctrl+Alt+Shift+O, in File and in the context menu) opens the selected Claude session with the “New session in the Claude app” dialog, with its folder and conversation already set, so you can choose the virtual desktop.
- Tools, “Project launcher for your phone”: folders where you can start Claude Code sessions from the mobile app or claude.ai/code, which work on this computer while Ctrl+IA is open.
- “Account usage limits” says your Claude plan's commercial name with its tier, for example “Ultra (Max 20x)”, and translates the tips in “What is using up your limit”.

### Fixes

- With Claude, “Account usage limits” no longer loses the “What is using up your limit” section, and if no 5-hour window is running it explains that instead of saying your account doesn't have one.

## Version 1.8.2 - 2026-12-18

### New

- File, “New session in the Claude app” (Ctrl+Alt+D): you choose the folder and, if it already has Claude conversations (from the app, the terminal or Ctrl+IA), continuing the most recent one is suggested, with everything Claude remembers; otherwise you start a new one. The new one opens in the app with the folder and your first message already filled in, or Ctrl+IA starts it with the model, effort and permissions you choose and moves it to the app when Claude answers. You choose Claude's main window or a new one (the app only opens it blank) and, if you have several Windows virtual desktops, which one you want the window on and whether you go to it.
- With Claude Code, the model list arrives live when you open “New session” and “Session options”, without sending anything, and each name says which version is behind it, for example “Opus (most capable), now Opus 5.5”.
- “Effort” offers only the levels the chosen model supports, with Claude Code and with Codex, and keeps the one you had when you change the model if the new one supports it.
- Claude Code stays open while a watch that Claude started with its Monitor tool lasts (a few minutes, an hour or the whole session), and Ctrl+IA tells you what it is watching.
- On claude.ai and in the mobile app, sessions with Remote Control have “ (Ctrl+IA)” after the title, to tell them apart from other programs' sessions.
- “Account usage limits” (Ctrl+Shift+Y) tells you your Claude plan, including whether it's Max 5x or Max 20x, and at the end the context of the open session: percentage used, how much has been used, how much is left and the model.
- With Codex in the modes that write, the agent can ask you for more permissions when it needs them (its permission request tool is turned on).

### Fixes

- With Claude Code, the notice that a command finished arriving right after the answer no longer opens an empty turn.

## Version 1.8.1 - 2026-12-06

### New

- Agents on a Windows computer over SSH: in Tools, “SSH computers”, the “System of the other computer” can be Windows, besides macOS and Linux. The other Windows computer needs the “OpenSSH Server” from Optional features. Folders are written like C:\Users\ana\projects\web or ~\web. They work as on a Mac: new sessions, “Check”, the sessions that computer already has in the list, and the console. As on this computer, Ctrl+IA never starts an npm .cmd launcher there: it uses the .exe program it calls, or node with its script.
- Automatic Claude Code remote control: if you have “Enable Remote Control for all sessions” turned on in Claude Code (in its /config), or your organization decides so, each Claude Code session in Ctrl+IA turns it on by itself and tells you; you can follow it from claude.ai or the mobile app. In Preferences, Agents, “Claude Code remote control when each session starts” lets you choose “As Claude Code says”, “Always” or “Never”. If you turn it off in a session, that session won't turn it back on by itself.
- More Claude Code notices: its warnings (a hook that blocks your message, settings that aren't applied...), which come in English; when the model refuses to answer and Claude continues with another one, or there's none to use; “Auto mode is checking whether the action is safe…” and why the turn stopped if it couldn't; whether fast mode is on, which is always billed as usage credits; and when Claude consults its advisor, warning you if it's Fable.
- Skills and commands that arrive once the session has started, for example from an MCP server, show up in Ctrl+/ without restarting.
- Messages from other Claude sessions and from channels: Ctrl+IA tells you who is writing and what. If Claude Code holds one, you're asked whether to deliver it to Claude, also deliver the next ones from your sessions (or from anyone), or discard it, with the message in view. What the conversation between sessions passes on reaches Claude marked as not written by you.
- Session, “Move what's running to the background” (Ctrl+Alt+Shift+A), with Claude Code: the commands and subagents the turn is waiting on keep running in the background and Claude carries on without them, like Ctrl+B in its terminal.
- The Claude Code model list also offers the other models Claude Code gives your account: specific versions, “opusplan” and your organization's.
- View, “How many sessions need you or are working” (Ctrl+Alt+Shift+T): says, without moving you, which sessions need you, which are working and how many have unread messages.
- In the session list, Ctrl+Alt+U reads the last reply of the chosen session even if you don't have it open.
- “Account usage limits” (Ctrl+Shift+Y) tells you, with Claude, how many usage credits you have left, how much you've spent this month and your cap, or that you've run out.
- The session list's “Last message” column no longer reads asterisks, hash signs or code: a code block is read as “Code block”.

### Fixes

- “Send now” with Claude Code no longer kills running commands or subagents: they keep going in the background.
- In a permission request, Enter with the focus on “Details” presses the harmless option, as in the rest of the dialog; before, it did nothing.
- When you answer an agent's question by typing, Enter sends your answer; before, it pressed “Don't answer” and what you'd typed was lost.
- Ctrl+Shift+A with nothing pending reminds you that, if the agent asked you something in its reply, you answer in the reply box.
- “Session MCP servers” with none explains how to add them.
- With Codex, an MCP server tool that fails without giving an error is marked as failed.
- If an agent closes because Windows shuts down or restarts, or because of a serious crash, the notice says so in words besides the code.

## Version 1.8.0 - 2026-11-29

### New

- Ctrl+IA in English: the whole program is now translated, including its menus, dialogs, alerts, speech and the messages from the agents. You choose it in Preferences, General, “Interface language” (“Automatic” follows the Windows language), and it takes effect when you restart. The user guide (F1), the keyboard shortcut list (Ctrl+F1) and What's new also appear in that language, and what Ctrl+IA tells the agent is in the chosen language, so the agent replies in it. Actions and file changes in the message list (“Run command”, “Modified file”, “Result”) are shown translated, in your earlier conversations too.
- If a usage limit on your account cuts off a reply from Claude Code or Codex, Ctrl+IA keeps your message and resends it on its own when the limit resets, and tells you at what time. You cancel it with Control+Period or by sending something else in that session. You can turn it off in Preferences, Agents.
- With Claude Code, Fable only appears in the model list if your Claude plan includes it (Max or Ultra). If your plan doesn't include it, Ctrl+IA sends nothing with Fable and explains why, instead of letting every message be charged to usage credits.
- If a turn with Fable starts being charged to usage credits, Ctrl+IA stops it and alerts you. From then on, before each message with Fable, it asks whether you want to send it with usage credits, change the model or cancel (which is what Enter does). Queued messages, questions asked aside and conversations between sessions are never sent with credits.
- New option in Preferences, Agents: “Stop Claude when it starts spending usage credits”, to do the same with any model.
- Claude's plan has a new option, “Approve without starting yet”: the plan is approved, but Claude doesn't change anything until you ask it to. In a conversation between sessions, the conversation waits for you to decide.
- Suggested messages: with the new option “Put the next message Claude suggests in the reply box” (Preferences, Agents), what Claude Code suggests you say next appears selected in the empty reply box: type over it to change it, or send it with Control+Enter.
- Ctrl+IA tells Claude Code and Codex what they don't have in Ctrl+IA (computer use, the browser pane of their apps, Codex Cloud), so they don't send you off to turn it on, and tells Claude whether Chrome is turned on or how to turn it on here.
- Import conversations from VoLlama: File, “Import sessions...” now also opens its .json files. Each one comes in as a read-only session with the file name as its title, its instructions, your messages and the replies, and you continue it with “Continue here” with any agent you like. Reasoning and tools are not brought over, and you are told so.
- A soft tap sounds when you reach the start or end of a list with the arrow keys, Home or End, in the session list, the message list and the other lists. It sounds once per key press, and you can turn it off in Tools, “Sounds...”.
- “About Ctrl+IA” tells you which build your copy comes from (for example, “Build: commit 1a2b3c4 on main, 2026-11-29”), and the “Report a bug” report includes it too.
- With Ollama, attached text files are read in any common encoding: files saved as “Unicode” (UTF-16) in Notepad are no longer rejected as not being text, and accented letters in files saved with the Windows encoding no longer come out garbled.
- “Account usage limits” (Ctrl+Shift+Y) tells you, with Codex, how many saved limit resets your ChatGPT account has and when the first one expires.

### Fixes

- Ctrl+IA no longer closes suddenly on some computers when it starts after an update. It happened when it wrote to the error log a Windows warning that the system itself resolves on its own (the one that occurs when the screen reader queries the window at the wrong moment).
- If the formatted view of the viewer stops working (blank pages and Escape that doesn't close it), Ctrl+IA notices within a few seconds, shows the same content as text and tells you. Until you restart Ctrl+IA, everything opens as text.
- When you enter the formatted viewer, the screen reader no longer says “wxWebView”: it says the document title.
- Safer opening of files named in a reply: files ending in a period or a space (“programa.exe.”), which Windows would still open as programs, are no longer opened with their program, nor are other types that run when opened (website shortcuts, desktop themes, Remote Desktop connections, Java applications and Ruby, Perl, PHP or Bash scripts, among others).
- Shift+Enter in the reply box no longer inserts a strange character that reached the agent: it now starts a new line, just like Enter.
- With “Let Claude use Chrome” turned off, Claude Code really starts without Chrome, even if its own settings have it turned on.
- Claude's limits are called by their names: “the weekly Fable limit” and “the usage credits limit”, instead of “the week with extra usage” and “extra usage”.
- When you close Ctrl+IA, pending tasks from a window that was already closing no longer run.

## Version 1.7.2 - 2026-11-28

### Fixes

- With Claude Code, a session in which you have given many permissions “for this session” (especially to long PowerShell or Bash commands) no longer stops working with the error “Couldn't start Claude Code: [WinError 206] The filename or extension is too long”. When they don't fit in the command that opens Claude Code, those permissions and the session instructions are passed to it in a file, and the session carries on as before, without losing any of them.

## Version 1.7.1 - 2026-11-28

### New

- If Ctrl+IA is inside OneDrive (or Dropbox, Google Drive or another folder that syncs with the cloud), it alerts you once and explains how to move it somewhere else without losing anything. Those folders lock files while they upload them and break updates.

### Fixes

- Shutting down or restarting Windows with Ctrl+IA open no longer gets stuck waiting on the “Do you want to exit Ctrl+IA?” question, nor makes Windows close the program abruptly. Ctrl+IA now closes on its own and in order: it stops the agents, saves the settings, and the next session no longer says that the previous one didn't end properly.
- If an update closes Ctrl+IA while you have a dialog open, such as “Installed agents”, an error no longer appears when it closes.
- When an update is installed, copying the files waits longer for files that an antivirus or syncing has locked for a moment, so the copy isn't left half done.
- Checking for updates no longer stops with “Access denied” when an earlier update attempt left its folder in data\temp\actualizacion half done and Windows won't let it be deleted (for example, after having Ctrl+IA in OneDrive). It is now deleted even if it has read-only files or folders and, if that still isn't possible, it is moved aside and deleted the next time Ctrl+IA starts. If even that isn't possible, the message tells you which folder to delete by hand.

## Version 1.7.0 - 2026-11-19

### New

- Import conversations from BasiliskLLM: File, “Import sessions...” now also opens its .bskc files, and you can choose several at once. Each one comes in as a read-only session, with its instructions, your messages and the replies, and you continue it with “Continue here” with any agent you like.
- Import a sound pack: in Tools, “Sounds...”, “Import a sound pack...” (Alt+I) installs in your own folder the WAV files from a ZIP that are named like a Ctrl+IA sound, tells you which ones it didn't use, and offers to switch to the “Custom” scheme.
- New option in Preferences, Agents: “Let Codex commands use the Internet without leaving the folder”. This way npm install, pip install or git push work in the modes that write in the folder, and Codex still can't touch files outside it.
- “Usage and limits” (Ctrl+Shift+U), with Claude Code, separates the equivalent cost of the last reply from the total for the whole session, with a decimal comma.

### Fixes

- Questions that the agent writes in its reply can now be answered properly with Ctrl+Shift+A. Before, if it put the options in a list (“1. SQLite 2. PostgreSQL”) or asked several questions in a row, the dialog only showed “Another answer” and the field to type in, with no way to choose with the arrow keys, and only the last question appeared. Now each option is chosen with the arrow keys (including the ones it writes just before asking “Which do you prefer?”) and all the questions appear, each with its options.
- A question without options no longer shows a list with a single item: you answer it by typing in its field. And when you type in “Your other answer”, “Another answer” is selected without your having to move down to it.
- Claude Code always accepts a typed answer to its questions, including when they come with options.
- The cost shown as “for the turn” with Claude Code was actually the total for the session.
- Codex no longer leaves its commands without Internet access when its settings allow it and the session has additional working folders or you change mode.
- Conversations held in Codex with another model provider (for example, a local one) are no longer sent to ChatGPT when you continue, fork or retry them, or ask aside.
- The lists in dialogs (“Additional working folders”, the items in the agent settings, the “Forward” destinations...) read each row only once and, if they are empty, say so (“There are no additional folders”) instead of “unknown”.
- If the last session in the view disappears (archived or hidden from outside) while the focus is on the list, “There are no sessions in this view” is said.
- The window title follows changes to the open session's name that come from outside (the agent's automatic title, another application), and it is no longer repeated when it doesn't change.
- An “&” in a group name is shown as is in View, Show.
- Opening a PowerShell console (to install or update an agent, or update Ctrl+IA) no longer fails if you started Ctrl+IA from PowerShell 7.

## Version 1.6.0 - 2026-11-14

### New

- Keyboard shortcuts the way you like them: Tools, “Keyboard shortcuts...”. Choose your own key for any menu action, remove its key or go back to the default, one by one or all at once. In “Change key” you only have to press the combination: it tells you right away whether no one else has it, which action will lose it, or why it can't be used. Changes take effect right away, without restarting.
- Ctrl+IA doesn't let you choose keys that would break something: the ones it uses to send, move around or copy, your screen reader's keys, editing keys, or a Ctrl+Alt combination that types a character with your keyboard (AltGr: €, @, #...). It always tells you why.
- Find an action: Help, “Find an action...” (Ctrl+Shift+F10). Type part of the name of any action, in any order and without worrying about accents, or its key, and press Enter to do it. Down Arrow moves to the results, which say the key and the menu of each one; the ones you use often come first.
- The keyboard shortcut list (Ctrl+F1) starts with “Your changed shortcuts” when you have changed any.
- Background activity (Session, Ctrl+Alt+A): the subagents and commands that the agent leaves working on the side, live, each with its status, its figures, what it is doing now, each step it takes and its summary. It updates on its own without moving you, and Delete stops the selected task. A sound plays and it is announced when each one starts and finishes.
- Ask aside (Session, Ctrl+Alt+S), with Claude Code and Codex: a quick question about the session that isn't added to it, even while the agent is working. The agent can't change anything when it answers, and you can ask follow-up questions.
- Compact the conversation whenever you want (Session, Ctrl+Alt+K), with Claude Code and Codex.
- Fork or retry from a message (File and the message's context menu), with Claude Code and Codex: a new session that remembers the conversation only up to that point. When you retry, your message goes back to the reply box so you can change it. The original doesn't change.
- Message list views (View, “Message view”, F11 and Shift+F11): everything, the conversation, only the replies, only yours, the actions, or errors and alerts, without losing your place.
- F12 and Shift+F12 jump to the agent's next or previous reply; Ctrl+Alt+U reads the last reply without moving you, and Ctrl+Alt+C copies it.
- View, “Read the whole conversation as a page” (Ctrl+Alt+L): each message is a heading, so you can jump from one to another.
- Replies are read without the formatting marks (hash signs, asterisks, table bars, link addresses) and, if you want, with “Code block.” in place of the code (Preferences, Announcements).
- New option to hear the reply sentence by sentence while the agent writes it, without waiting for it to finish (Preferences, Announcements; off by default).
- If the agent ends its reply by asking you something instead of using its question tool, the session changes to “Needs you” and Ctrl+Shift+A opens the question; what you answer reaches it as your next message. Offers to carry on (“Do you want me to run the tests?”) don't count.
- What you dictate with Windows+H in the reply box is read when you stop dictating.
- New sounds: a soft heartbeat every few seconds while the agent is working, a problem with the agent's service, and a subagent or background command starting or finishing.
- Clicking a Windows notification from Ctrl+IA takes you to the session that sent the alert.
- Usage and limits (Ctrl+Shift+U), with Claude Code: where the context is going, part by part.
- Important alert if Claude Code starts spending paid extra usage.
- Errors keep what the agent said exactly as it was: the message viewer shows it at the end, under “Technical details”.
- Session MCP servers (Ctrl+Alt+M): Ctrl+D turns a server off or on only in this session, without touching the agent's settings; Ctrl+Shift+D does it in the settings, asking first. Signing in opens the page in the browser when the agent provides it.
- Follow a Claude Code session from claude.ai or your phone: Session, “Follow on claude.ai (remote control)...”.
- Remove from the queue a message that hasn't gone out yet: Delete on it in the message list; it goes back to the reply box.
- Attach files by dragging them from File Explorer to the window, and remove a single attachment with Ctrl+Shift+F, “Remove one...”.
- Turn status (Ctrl+Shift+T) tells you how long the last turn lasted, which subagents and commands are still running, and how many requests Codex has decided with its automatic review.
- When you exit, if the reply box has something typed that hasn't been sent, Ctrl+IA alerts you.
- Without a screen reader, the Control key silences Ctrl+IA's Windows voice.
- Session instructions and additional working folders, in “New session” and “Session options”, with Claude Code and Codex: what the agent should keep in mind throughout the session (up to 8,000 characters) and other folders where it can work (never a whole drive).
- Preferences, General, “Projects base folder”: in “New session” you only need to type the project name. It also accepts “~” and a path pasted in quotes, and if the folder doesn't exist, Ctrl+IA offers to create it.
- The isolated copy in “New session” can start from what the folder has, from the latest version of origin's main branch, or use a branch that already exists, yours or origin's.
- “Installed agents”: an “Available version” column (agents installed with npm) and an “Update…” action, which opens `claude update`, `agy update` or `npm install -g` in a console depending on how the agent is installed, and never while a session of that agent is working.
- “What the agent knows about you”: edit the file right there (F2; Ctrl+S saves, with a backup first), add and delete Claude Code memories, and create Claude Code or Codex subagents, without ever replacing anything.
- “Session lists” has two new pages: “Approvals” (what Codex's automatic review decided, with its reason) and “Uncommitted changes in git” (the files that git sees as changed or new, including what was changed with terminal commands, with their lines).
- Claude Code: alerts when it starts compacting and how it ends (with the figures), when it changes mode on its own (the session remembers it), about problems with its service with the reason in plain words, when it carries on with another model, and about what it saves in its memory. If you reach a usage limit, it says which one and when it resets, and it now sees all the limit windows.
- Claude Code: if a subagent asks for permission, the request says which subagent it is. When you stop the turn with Ctrl+., the subagents stop too.
- Claude Code: reasoning is saved and shown (with the option in Preferences, Messages), also when you open sessions from the terminal or the app.
- Claude Code: changing the model takes effect right away, without restarting it. If it doesn't accept a permission mode, you are told and the session goes back to the previous one.
- Claude Code: action alerts are shorter: only the file name and, for edits, how many lines are added and removed.
- Codex: the `/compact`, `/plan`, `/memories on|off` and `/goal` commands (also in Ctrl+/), and its folder skills as `$name`.
- Codex: messages longer than 32,000 characters: Ctrl+IA delivers them in a temporary file that is deleted when the reply finishes.
- Codex: “Session MCP servers”, session commands, forking, asking aside and background activity (with command output as it arrives) also work with Codex.
- Codex: “Allow … with any arguments” also works when Codex runs the command inside PowerShell; the rule stays tied to that PowerShell.
- Codex: if a conversation no longer exists in Codex, Ctrl+IA says so clearly. The list also includes the ones from `codex exec` and other providers.
- Preferences, Agents: “Ask Claude to ask questions with its question tool” and, experimental, “Let Codex ask with its tool outside Plan mode too” (both off).
- Command Code joins the known ACP agents (Preferences, Agents, “Show other known ACP agents”).

### Fixes

- Claude Code: subagents and background commands are no longer cut off after 10 or 20 minutes; the turn waits for them to finish and, if Claude Code closes with any of them half done, it says so.
- Claude Code: changing the response style, the skills or the instructions in the middle of a conversation had no effect; now it does.
- Claude Code: the compaction alert didn't say how much context had been freed.
- Codex: permission requests from its subagents were denied without asking you; now they reach you.
- Codex: “Search all sessions”, the session report and restoring from a backup barely saw Codex conversations, because the new versions save them in databases; now they read them (without changing anything).
- The access key of a disabled field in “New session” or “Session options” no longer takes you to the next field.
- When a dialog opens, NVDA no longer reads all at once the labels of fields that have a fuller name, and a simple list is no longer read twice when you reach it with Tab.

### Improvements

- What Codex allows only with its automatic review no longer fills the conversation or gets announced one by one: you can see it with “Show tools” (Ctrl+T), and Turn status gives the counts. What it doesn't allow is always announced, once and without cutting off what you are listening to.
- If your screen reader restarts, Ctrl+IA starts speaking through it again on its own.
- At startup, leftovers from opened backups that an interrupted shutdown may have left behind are deleted.

## Version 1.5.3 - 2026-11-01

### New

- Session, “Session MCP servers...” (Ctrl+Alt+M), with Claude Code: the current status of your MCP servers and connectors, how many tools each one has, where it comes from and why it fails. From there you reconnect them, turn them on or off, and sign in to them, without leaving Ctrl+IA.
- Preferences, Agents, “Maximum time to connect each Claude MCP tool” (Alt+X): 10 or 30 seconds (the default), 1, 2 or 5 minutes.
- “Agent tools” (Ctrl+Alt+H) with Claude Code gives the current status of the servers, with the reason, and not the status from when the reply started.
- Preferences, Announcements, “Speak with the Windows voice when there is no screen reader” (Alt+W): if you can see the screen and don't use a screen reader, uncheck it to use Ctrl+IA silently. Without a screen reader, Ctrl+IA read the replies and alerts aloud. With it turned off, everything stays on screen, and important alerts and the Ctrl+H help appear in a box. It doesn't affect NVDA, JAWS or any other screen reader.
- Report a bug: Help, “Report a bug...” prepares a report with what happened, what you expected and the steps, and shows exactly what will be included before you send it. It includes the versions, each agent (version, whether you're signed in and how it is installed), how many sessions there are of each type and the status of the open session's MCP servers, without your account, your paths, your session titles, your messages or the servers' command or address. “Copy” puts it on the clipboard, and “Open an issue on GitHub” opens it in the browser so you can send it yourself.
- Export many sessions to separate files: File, “Export several sessions...” now has “Format” and “Destination folder” to save each session in its own Markdown, HTML or text file. It runs in the background and tells you how far along it is. It never replaces anything (if the name exists, the new file gets a number), a session that fails doesn't stop the others, and there is a summary at the end.
- Session commands in Claude Code: commands and skills designed for the Claude desktop app, such as /wrap, now have the tools they need. Claude can see the list of your sessions and, asking you for permission, search them, read their messages and hide the Ctrl+IA ones. Sessions from other programs and imported sessions are still read-only. They come with the “Give agents the Ctrl+IA tools” option.
- The diagnostic package also includes information about your agents and how many sessions you have, without anything personal.
- Send the reply to another session (Ctrl+Alt+R): the list ends with “New session...”, which opens that dialog with the reply as the first message so you can choose the agent, the folder and the mode. It suggests the agent and folder of the source session.
- Send the reply to another session: a new checkbox uses it to start an automatic conversation between the two sessions, also with a new session. The session that receives it answers first, and whatever you add after the reply reaches it as your own words. If it can't be done, the checkbox says why.
- Automatic conversation between sessions: each reply is passed on with the list of files it changed in that turn, so whoever reviews knows what to look at.
- Automatic conversation between sessions: it stops on its own if the replies repeat themselves or if the agents just thank each other, and it says why.
- Automatic conversation between sessions: with the “Approve each handoff manually” option, each reply waits for you to see it with Ctrl+Alt+Shift+E: you can carry on, change it or stop.
- Automatic conversation between sessions: builder and reviewer, second opinion, debate, and plan and execution templates, which fill in the instructions for the two sessions. They don't change their permissions.
- Automatic conversation between sessions: before starting, Ctrl+IA checks your usage limits, without spending quota, and asks you if any of them is close.
- Automatic conversation between sessions: while they talk, you can address one of them with “@Codex ...”, “@both ...” or “Codex, ...”. That message goes separately: its answer isn't passed to the other session and doesn't count as a turn.
- Automatic conversation between sessions: what they said to each other is no longer lost when you close it. Ctrl+Alt+Shift+C shows the last one, and “Saved conversations between sessions” (Session menu) gathers them so you can read or delete them. If you delete one of the two sessions, its saved conversation is deleted too.

- Backups, in Tools, “Backups”. “Back up now...” (Ctrl+Alt+B) saves in a single .zip the history, memory and settings of Claude Code, Codex, Gemini CLI and Antigravity, and your Ctrl+IA data, in case you lose or change your computer. It never includes the agents' sign-ins or keys. It runs in the background, with the progress in the status bar, and it is read back in full before it is considered good; “Stop the backup in progress” leaves nothing half done.
- Backups can be encrypted with a passphrase (AES-256, including the file names). 7-Zip opens them if the passphrase has no ñ or accented letters. The passphrase isn't saved in the backup: if you forget it, the backup can't be opened.
- “Schedule backups...”: every day or every week, how many to keep and in which folder, with the passphrase protected by Windows for your account. Ctrl+IA checks it when it opens and every ten minutes, and makes the backup without disturbing you; if it fails, it tells you at most once a day. It only deletes old backups from this computer, and only after a complete backup.
- “Check a backup...” reads a backup back and tells you whether it is complete.
- “Restore from a backup...”: you choose with checkboxes which Ctrl+IA, Claude Code, Codex and Gemini CLI sessions come back, as read-only imported sessions, with their groups and their hidden mark. Restoring again updates them instead of duplicating them, and the agents' files are never touched.
- Kept chats: Claude Code deletes its old conversations (30 days by default), and now Ctrl+IA keeps a copy of the ones from the terminal, the app and Cowork, little by little and without slowing anything down. If the original disappears, the session stays in the list, with the source “kept copy”, and it can be read, searched, exported and continued in a new session. You can turn it off in Preferences, History, which also tells you how long each agent keeps them.
- Add to the running turn (Ctrl+Alt+Enter) with Claude Code: it now tells you when Claude picks up your message and, if it had already finished, tells you that it is answering it.
- Codex: two new permission modes, “Read-only, with automatic review” and “Project folder, with automatic review”. What Codex would ask you, it decides itself with a subagent that assesses the risk. They are chosen per session and are never the default. Each decision is announced, what it doesn't allow is sent to you as a notification, and all of them can be read in Session permissions (Ctrl+Shift+M), in “Automatic review decisions” (Alt+D).
- Session permissions shows Codex's saved rules, one per line and with their file: “Allowed without asking”, “Always asks” or “Never allowed”. Ctrl+IA only reads them: it never runs or changes them.
- “What the agent knows about you” (Ctrl+Shift+K) includes Codex's memory, without the summaries of past conversations.
- New style for reading changed lines (Preferences, Messages): each removed line is followed by the line that replaces it, marked with !- and !+.
- If Codex renamed a file, its changes start with “Renamed from:” and the list says so in its row.
- The formatted viewer of a message always says who wrote it: the author is the first heading, and the message's own headings go below it.
- New “Unconfirmed” and “Not delivered” indicators in the Indicators column, with their option in Preferences, List reading.

### Fixes

- Claude Code: MCP tools that are slow to start are now available from your first message. Claude Code only waited 5 seconds: anything that uses npx, uvx or Docker usually takes longer, so it started without those tools and said it didn't have them or that they had disconnected, even though they worked in a console. This didn't happen with Codex because it waits for each server. Now it really waits, up to the time set in Preferences, and up to eight servers connect at once instead of three.
- Claude Code: if an MCP server can't connect or needs you to sign in, Ctrl+IA tells you in the conversation, once and with the reason in plain words. Before, it said nothing and you only saw that Claude didn't have the tool.
- Claude Code: an MCP server that fails to start is retried on its own once, when the reply finishes, and if it connects you are told. Before, it stayed disconnected until Claude Code closed. This covers the first run of an npx or uvx command, which runs out of time while downloading.
- Claude Code: if it takes more than a few seconds to start because it is connecting your tools, it tells you.
- Claude Code: opening Ctrl+IA from a terminal in the Claude desktop app no longer turns off waiting for MCP servers.
- Message list: the focus stays where you left it when new messages arrive, even if you left it on the last one. Before, when you went to the reply box from the last message, each new message took you to the end, and when you came back with Alt+2 you lost your place. Now you keep moving down from there, and End takes you to the last one. You also don't lose it if the list reloads.
- Your Windows account name could be left uncovered in the diagnostic package if a path ended the line or was followed by more text.
- Claude Code: if a Ctrl+IA session has gone unused for so long that Claude Code deleted its conversation, an error in English no longer appears. Ctrl+IA explains it and offers to carry on with the context: the agent starts a new conversation, your next message brings it what was saved in the session, and what didn't get through goes back to the reply box, without being sent on its own.
- A message added to the turn that the agent rejected went back to the reply box and stayed in the list as sent: if you repeated it, it was duplicated. Now it is removed from the list.
- A message added to the turn is no longer treated as not sent without knowing for sure. If the agent closes or doesn't answer, it stays in the list marked “Unconfirmed”, doesn't go back to the box and is never resent on its own; with Codex, only an explicit rejection counts as not sent.
- A removed or added line that started with “-- ” or “++ ”, like an SQL comment, wasn't counted or was read as a file header.
- When a Codex session is read again, denied or failed file changes no longer count as changed files.
- “Who reviews approvals” in the Codex settings had no effect: now it makes “New session” suggest the mode with automatic review.

## Version 1.5.2 - 2026-10-22

### Fixes

- Claude Code: what you allowed “always in this folder” while using a skill works again. With the rename in 1.5.1, the sample skills moved from data\agentes_ejemplo to data\skills_ejemplo, yours from data\agentes to data\skills, and in Claude Code from “ctrlia-agentes:name” to “ctrlia-skills:name”. Permissions saved with the old names no longer matched, and Claude Code asked again about things you had already allowed. Now Ctrl+IA also passes them to Claude Code with the new names, without changing your settings files. The same goes for what you have as “Never allowed” and for what you allowed only for one session.
- Claude Code: what you allow “always in this folder” with a skill's script also works in your following conversations. Before, it only worked in the conversation where you allowed it, because each conversation sees its skills in a different folder. In addition, Claude can read your skill files through that folder without asking you for permission, only read them, as it already could in their original folder.
- Claude Code: the “does not support this model” error now appears in plain words and tells you what to do: your Claude Code is too old for the chosen model, so update it by typing “claude update” in a console, or choose another model in “Session options” (Ctrl+Shift+O).
- The 14 sample skills finally reach people who update from Help, “Check for updates...”, whatever version they come from: until now the updater didn't copy them (only people who downloaded the whole program had them), and Ctrl+IA considered them loaded even though they weren't there. If your catalog has none of them, they are added once, in the “Ctrl+IA examples” category. The ones you already have don't change, and if you remove them later they don't come back on their own.
- Antigravity: the session list shows its conversations again. If a conversation had no date set, none of the Antigravity conversations appeared, and the log filled up with the same error every few seconds.

## Version 1.5.1 - 2026-10-22

### New

- The “agents” in the catalog are now called by their proper name: **skills**, folders with a SKILL.md that explain to the AI agent how to do a job. Tools, “Skill manager...” (Ctrl+Alt+G); in “New session”, “Catalog skills for the session”; in “Session options”, “Session skills”; “Restore the sample skills”; and in Claude Code they appear as “ctrlia-skills:name”. They work the same as before, with any AI agent. When you open this version, Ctrl+IA moves your catalog, your skills (data\skills) and the sample skills (data\skills_ejemplo) to the new names on its own, without losing anything.
- This version includes all the new features of 1.5.0, the first version also published on GitHub (github.com/hxebolax/CtrlIA): they are listed below.
- Undo file changes from a message (Ctrl+Alt+Z, in the Session menu and in the context menu of your messages), with Claude Code, Codex, Antigravity, Gemini and ACP agents. Before each message, Ctrl+IA saves the state of the files in the folder in a separate repository that never touches yours, and you can return them to how they were before any of your messages, seeing first what will happen to each file. “Redo undone file changes” (Ctrl+Alt+Shift+Z) reverts the last undo. With your next message, the agent knows which files have been reverted. In SSH sessions, only with Claude Code. You can turn it off in Preferences, Agents; it needs Git for Windows.
- Ctrl+IA tools for the agents: they can alert you to something important (with speech and braille and, if you're not in the Ctrl+IA window, with a sound and a Windows notification), mark their session as finished as with Ctrl+D, and change its title. They only affect their own session, and each use stays in the conversation as a Ctrl+IA message. They work with Claude Code (also over SSH), Codex, Antigravity, Gemini and the ACP agents on this computer, and they appear as “ctrlia” in “Agent tools” (Ctrl+Alt+H). You can turn them off in Preferences, Agents.
- Status of the PR and of the automatic checks (CI) for each session, with any agent: if the folder is a GitHub repository and its branch has a PR, Ctrl+IA alerts you once when the checks fail or pass, when the PR is merged and when the review requests changes. In the Session menu, “PR and checks” (also in the context menu of the session list): view the status (Ctrl+Alt+P), open the PR in the browser, copy its link, read the checks failure and ask the agent to fix it (it prepares the message without sending it). Properties and Turn status say how it's going. It needs the gh tool with your GitHub sign-in; you can turn it off in Preferences, Announcements.
- Automatic conversation between sessions (Session, Ctrl+Alt+Shift+R): two Ctrl+IA sessions, with any agent, talk to each other on their own for the number of turns you choose (4 by default, up to 20); for example, Claude writes and Codex reviews. It stops when one of them writes [FIN], when it reaches the maximum, if a turn fails, or if you stop it (Session, “Stop the conversation between sessions”, or Ctrl+. in either of the two). Permissions and questions still come to you: the conversation pauses until you answer. “View the conversation between sessions” (Ctrl+Alt+Shift+C) shows what they have said to each other, in order.
- Session lists (Ctrl+Shift+I): five new pages, “Errors” (Ctrl+9), “Commits” (Ctrl+0), “Issues and PRs”, “Files read” and “Your messages”; a “Filter” box (Ctrl+F) that narrows the list ignoring case and accents and says how many are left (“3 of 12”); and “Show” (Ctrl+T) to see the whole session or only the selected message or its turn. Codex sessions also fill in commits, errors and files read.
- Notes on favorite messages, as a reminder: Ctrl+Alt+Shift+N, the favorite's context menu, or F2 in the favorites list. You hear the note when you go to the favorite with Alt+Arrow, it appears in the Indicators column (“Favorite: note”), and it has its own column in the favorites list.
- Continue on this computer a session imported from another one: “Continue here” creates a new session in which you choose the agent and the folder, with the imported session's messages there for you to read. Your first message reaches the agent with the earlier conversation in front of it (trimmed if it is very long, and the agent is told so). The imported session doesn't change.
- Divider between the messages and the reply box: you drag it with the mouse (double-clicking puts it back in place) and, with the keyboard, View, Window layout, “A little more space for the messages” (Ctrl+Alt+Shift+Down Arrow) and “A little more space for the reply” (Ctrl+Alt+Shift+Up Arrow). It is remembered. It never receives the focus.
- Rewritten user guide (F1): half as long and with everything the program does, checked against the program itself, with a table of what each agent can do. The keyboard shortcut list (Ctrl+F1) is complete: it adds the keys for the reading pane, the checkbox lists, sending to another session and the conversation between sessions, and corrects several descriptions.
- New option in Preferences, Announcements, off by default: fun words in the status bar while the agent writes (“Pondering…”, “Stitching…”). They are never spoken.

- Updates from two places: the Ctrl+IA server and GitHub (github.com/hxebolax/CtrlIA, where the program's code now also lives). If one doesn't respond, the other is used, and if GitHub has a newer version, that one is offered; the package's signature and fingerprint are always checked before installing. They also bring the new sample skills.
- When the new version has been downloaded, Ctrl+IA asks only once whether you want to restart now to apply the update, and warns you about sessions where the agent is working. It no longer asks afterwards whether you want to exit. With “Later”, nothing is installed and the download is kept for when you request it from Help, “Check for updates...”.

### Fixes

- “New session” no longer gives an “Unexpected error” (wxAssertionError in IsChecked) when it opens with NVDA: the screen reader asked about a checkbox in the skills list that had just changed and Ctrl+IA didn't check for that. It affected all checkbox lists.
- The new version box shows what's new only when it has been published; it no longer says that the server hasn't published it. The update progress is also spoken when the alert arrives on its own.
- Antigravity: the model list in “New session” and “Session options” only includes the ones your Antigravity CLI announces. Since its version 1.4.4 it no longer accepts the generic names “flash”, “pro” and “flash_lite”, and choosing them made the session fail. If an already saved session uses a model that Antigravity doesn't recognize, Ctrl+IA tells you, carries on with the default model and remembers it; you only have to send the message again.

## Version 1.5.0 - 2026-10-21

First version also published on GitHub. All its new features and fixes are in 1.5.1.

## Version 1.4.4 - 2026-10-21

### New

- Agent manager (Tools, Ctrl+Alt+G): a catalog with your agents, the folders with a SKILL.md that explain to the AI agent how to do a job (checking accessibility, writing tests, translating...). Add at once all the ones in a folder, choosing with checkboxes which ones and with what category; add one; create a new one with a template SKILL.md; change its name, description, category and notes; view it or edit it in your editor; open its folder or remove it. F5 checks whether any SKILL.md has changed or is no longer there. The catalog can be exported and imported.
- 14 sample agents ready to use (wxPython accessibility, tests, translations, database, logging, updater and more): they are added to the catalog the first time, in the “Ctrl+IA examples” category and with “(example)” after the name, so you can see how they are used, edited or removed. If you remove them, “Restore the sample agents”, in the manager, adds them again.
- Agents in sessions, with any AI agent: in “New session” and in “Session options” you choose with checkboxes which agents from the catalog the session uses. Claude Code loads them as the session's own skills (and can read their folders, only read, without asking you for permission); Codex, Antigravity, Gemini and the others are told with your first message which agents they have and where each SKILL.md is, and they read them when needed; Ollama and SSH computers receive their content. Ctrl+IA never copies, changes or deletes your agent folders.
- Favorite messages in any session, with any agent (including sessions from other programs and imported ones): Ctrl+Alt+F marks or unmarks the selected message, and Alt+Up Arrow and Alt+Down Arrow take you to the previous or next favorite in the message list and in the reading pane, even if it is among the earlier messages that haven't been loaded yet. This way you get straight back to an important reply even if many messages have arrived since.
- View, “Favorite messages...” (Ctrl+Alt+Shift+F): the favorites from all sessions; Enter takes you to the message, Delete removes it from favorites and Ctrl+C copies its text. New “Favorite” indicator in the Indicators column.
- Ctrl+O opens in the Claude desktop app the Claude Code sessions created in Ctrl+IA too (the app imports them the first time, and from then on they appear in its list), and in the Codex app the Codex sessions created here.
- Session, “Agent tools...” (Ctrl+Alt+H): what the agent has loaded in the session, with Claude Code and Codex: MCP servers and connectors with their status, plugins, skills and, in Claude, subagents and tools.
- “New session” also has the “Response style” (Claude Code) and remembers the last one you chose.
- Two new sounds, with their checkbox in Preferences, Sounds: when the agent summarizes the conversation to free up memory (compaction) and when you get close to your account's usage limit.

### Fixes

- Claude Code now has the Chrome tools: “Let Claude use Chrome (Claude in Chrome)”, in Preferences, Agents, comes turned on (and is turned on once when you update). Before, it came turned off and Ctrl+IA sessions couldn't use the browser. The desktop app's own browser pane and computer use only exist inside that app.
- When you quote two or more passages in your reply (Ctrl+R), Ctrl+IA adds a sentence at the beginning that explains to the agent that you are replying in parts, below each quote, so it relates each quote to your reply.
- Codex: if a session used a retired model and Codex switched it to another one, Ctrl+IA remembers it; before, when you opened Ctrl+IA again, it gave the error again.
- When you open a session, the focus no longer lands on an “Allowed…” alert that Ctrl+IA left at the end when it answered for you with a rule, but on the last reply.
- Checkbox lists (Sounds, Columns, Group and the new agent lists) always say whether each item is checked and announce it when it changes; Space works even if none is selected.

## Version 1.4.3 - 2026-10-21

### New

- Claude Code: “Always allow in this folder” in its permission requests, when Claude Code offers it (always with external tools, the MCP servers). Claude Code itself records it in the .claude\settings.local.json file in the project folder, just like its “Yes, and don't ask again” in the terminal, and it won't ask you again in any conversation in that folder. You can see it and remove it in Tools, “Agent settings” (Ctrl+Shift+W), Claude Code, scope “Project, only you”, “Allowed without asking”.
- Claude Code: with a tool from an MCP server, you can allow all the tools of that server at once, with “Allow all of ‘server’ for this session” or “Always allow all of ‘server’ in this folder”.
- Antigravity: when it can't use an external tool (MCP server) because it lacks permission, Ctrl+IA tells you which tool and which server, and offers “Allow and retry” (only that tool) or “Allow the whole server and retry”.
- Antigravity permission rules (Tools): new rule type “Use the tools of an MCP server…”.
- Session, “Attach copied content (image or files)” (Ctrl+Alt+V): attaches the image or files you copied, even if what you copied also includes text.
- Send the reply to another session (Ctrl+Alt+R, in the Session menu and in the context menu of each reply): passes the chosen reply, or the agent's last one, to another of your Ctrl+IA sessions, of any agent, so it can review it or answer it. It starts with a line that says which agent wrote it, you can change it before sending it, and Ctrl+IA takes you to that session so you can hear its answer; Ctrl+Alt+R and Enter send it back to the first one.
- Add to the running turn (Ctrl+Alt+Enter) also works with Claude Code: your message reaches what it's doing without stopping it.
- Claude Code: “Response style” in “Session options” (Ctrl+Shift+O): “Concise” (short replies, comfortable to listen to), “Proactive”, “Explanatory”, “Learning” or your own, only for that session and without changing Claude Code's settings.
- Claude Code: new option in Preferences, Agents, “Let Claude use Chrome (Claude in Chrome)” (Alt+U), off by default, so Claude can see your tabs, read pages and fill in forms with your permission.
- Claude Code: “Allow for this session” also saves the folder Claude Code suggests when the action works outside the session folder, so in the following messages it doesn't ask about the same thing again. The details tell you which folder, and a whole drive or the root of a shared network folder is never saved.
- Session permissions (Ctrl+Shift+M): the saved folders appear along with the rules, and the new field “Rules in {agent}'s settings” (Alt+S) shows, read-only, what Claude Code's own settings allow, always ask about or never allow in that folder, with its file, and whether any rule is waiting for the folder to be trusted. With Codex, it says how many rule files of its own it has.
- Claude Code: if, in a question, Claude adds a preview to an option (a draft, code...), the dialog shows it next to the option.
- Claude Code: if Claude schedules coming back to something later (checking something in a few minutes, or a recurring task), Ctrl+IA tells you and keeps Claude Code open until then, so it isn't lost.
- Clone a GitHub repository: the repositories of your organizations also appear, with an “Owner” column, and the row “Another repository: type owner/name by hand...” is always there.
- Properties (Alt+Enter) says which branch the session folder is on and whether it is a normal repository or an isolated copy.
- “What the agent knows about you” (Ctrl+Shift+K) also shows Codex's skills, saved commands and AGENTS.override.md files, has a column with the modification date and can be sorted (most recent, oldest, by name or by agent) with the Applications key; the order is remembered.
- Codex: if it works with fewer permissions than you asked for (for example, read-only because Windows isolation isn't set up), Ctrl+IA tells you once and explains how to fix it.
- The session lists have a new page, “Decisions” (Ctrl+8): the questions the agent asked you and the plans it proposed, with what you answered. Enter shows them in full and Ctrl+C copies them. In Ctrl+IA sessions, starting with this version.
- A file's changes are read with words: “Line 12, added: …”, “Line 13, removed: …”. In Preferences, Messages, “How changed lines in a file are read”, you can also choose short words (“Plus 12”, “Minus 12”) or the + and − signs, as in Git. Saving the changes as a file always saves the original.
- Claude Code responds sooner: it stays open between one message and the next, instead of starting again each time, so it doesn't reload or reconnect its external tools (MCP servers and connectors) with every message. It closes by itself after a while without messages and opens again when you write. You choose this in Preferences, Agents, “Keep Claude Code open between messages” (Alt+K): 5, 15 (default), 30 minutes or 1 hour, or “No” to start it for every message as before. If you change the model or the effort, or remove session permissions, Claude Code restarts by itself before the next message; the permission mode changes right away. Codex, Antigravity and the ACP agents (such as Gemini CLI) already worked this way.
- Codex tells you if one of its external tools (MCP server) couldn't start, with the reason, or if you need to sign in to it again (“codex mcp login” and its name). You are told once, not all the time.
- Keep using the original session instead of a copy: turn on Preferences, History, “When continuing another program's session, keep using the original instead of copying it” (Alt+K). With it, “Continue here” and writing in a Claude Code or Codex session from the terminal, from its app or from your Mac over SSH keep using that same session: what you discuss in Ctrl+IA shows up there afterwards, for example if you go back to the Mac terminal. For safety, this is only done if the session isn't open in the other program and hasn't been used in the last two minutes; if it is, Ctrl+IA explains why and offers you a copy. It comes turned off: by default, a copy is still made.
- “Continue here” brings the earlier conversation: the new session starts with all the messages the original already had, so you can read it in full in Ctrl+IA. Before, it started empty, even though the agent did remember it.
- New option in Preferences, Agents, “Wait for Claude's MCP tools to connect before each message” (Alt+T), on by default (see Fixes).
- Read and reply at the same time: in the message viewer (Enter in the message list), Alt+3 takes you to the reply box without closing it, and Alt+6 takes you back to the viewer from the main window. This way you can read a long message and answer each point as you go.
- Quote in the reply (Ctrl+R, also in the Session menu): adds whatever you have selected in the viewer or in the reading pane to your reply, as a quote, so you can answer point by point (in the formatted viewer, select, press Ctrl+C and then Ctrl+R). With nothing selected, in the text viewer and in the reading pane it quotes the paragraph you are on, and in the message list, the whole message. The focus doesn't move: you keep reading and write whenever you want with Alt+3.
- New session from a message (Ctrl+Alt+N, in File, in the message's context menu and from the viewer): opens “New session” with the same agent, the same folder (or the same computer over SSH) and the message, or whatever you selected from it, quoted as the first message. Write below it what you want to explore and create it. It works with all agents.
- “New session” remembers the model and effort you chose last time with each agent and suggests them, including those from the real model list of Codex and Antigravity. What you change in “Session options” also counts.
- “Session options” (Ctrl+Shift+O) shows the real model list of Codex and Antigravity, like “New session”.
- Claude Code: when an external tool (an MCP server) asks you for information, to open a link or to confirm something, Ctrl+IA asks you. Before, it was canceled without telling you anything.
- The sessions your Mac or Linux computer already has appear in the list: Claude Code sessions from its terminal and its desktop app, and Codex threads, alongside the Windows ones. You only need to have the computer in Tools, “SSH computers”; Ctrl+IA reads them over SSH without installing or changing anything on it, at startup, every half minute and with F5, and the list never waits for the other computer.
- You always know which computer each session belongs to: the Source column says so (for example “Terminal on Studio Mac (SSH)”), there is a new column, Computer (“This computer (Windows)” or “Studio Mac (macOS)”), which you add in View, “List columns...”, and two new views in View, Show: “Only from this computer (Windows)” and “From other computers over SSH”. Properties also tells you the computer, and Ctrl+F finds sessions by its name.
- When you open a session from the other computer, its messages are brought over, and if someone keeps working on it there, the new content appears by itself. “Continue here” continues it on the same computer and in the same folder.
- If the computer is off or doesn't respond, Ctrl+IA tells you once, keeps showing the last thing it read and lets you know when it responds again.
- New checkbox for each computer, “Show this computer's existing sessions in the list” (Alt+L), checked by default: uncheck it if the computer is usually off.

### Fixes

- Claude Code no longer asks you for the same permission several times. When it used the same external tool (MCP server) several times at once, a request arrived for each use, and allowing the first one for the session didn't remove the others. Now it only alerts you to the first one, and when you allow it for the session or always, the other identical ones are allowed with your same answer and Ctrl+IA tells you so.
- Permission requests for external tools say which tool it is and from which server, for example “Claude wants to use ‘Echo’ from the MCP server ‘test’”. Codex requests from your own MCP servers no longer appear in English.
- Claude Code: if a tool must be confirmed every time (for example, because your organization requires it), “for this session” and “always” are no longer offered, since they wouldn't work. In “Plan only” mode, the request warns that Claude Code always asks about MCP tools that can change something.
- Reading your Claude usage limits and its list of commands no longer starts your external tools (MCP servers). Before, each query started them, and the ones that open the browser or ask you to sign in did so for no reason.
- Antigravity: an action that fails or is denied appears as finished, with its reason; before, it stayed as if it were still running.
- Pasting an image with Ctrl+V in the reply box also works with images copied in the browser and in applications that only provide them as PNG, and with files copied in File Explorer, which are attached as they are. Screenshots that could end up transparent (empty) look right.
- If what you copied includes text and an image, such as an Excel cell or a Word paragraph, Ctrl+V pastes the text, as in any program, instead of attaching the image. It tells you there is an image, and Ctrl+Alt+V attaches it.
- What you copy from Ctrl+IA (a message, the report, the details of an error, the title of a session...) stays on the clipboard even if you close Ctrl+IA.
- Claude Code: “Send now” right after sending, while Claude Code was still starting, could make the new message arrive before the first one. Now it waits in the queue and goes out as soon as that turn ends. And if a turn really fails, you see the error, instead of it being mistaken for an interruption.
- Installed agents: if Claude Code is installed the old way, with npm, it no longer just says it isn't installed: it explains how to switch to the version Ctrl+IA can use.
- Sessions from other programs whose conversation no longer exists (Claude Code deletes old ones after a while) say “conversation not available” in the list, and when you open them an alert explains why.
- Ctrl+IA no longer freezes when an agent sends a huge message.
- Codex, safer: “Allow … with any arguments for this session” only applies in the session's main folder, and with git it always asks again if the command forces or deletes, goes to another folder or address, or if there is another repository inside the folder. Its help warns that it can run outside Codex's isolation. For commands, Codex's own “Allow for this session” is no longer offered, since it stayed valid even if you switched to a more restrictive mode.
- Codex: if a conversation used a model that no longer exists, the error explains it in Spanish and asks you to choose another one in “Session options”; “Continue here” no longer suggests that model, it uses the default one and tells you so.
- The “Indicators” column no longer says “Question” just because the message ends with a question mark. Now it says “Question awaiting answer”, “Permission granted”, “Plan approved” and the like when the agent really asked you a question or asked you for something, and it changes when you answer. There are new indicators for actions with errors, stopped turns and attached files; each one can be turned off in Preferences, List reading.
- Claude Code: it no longer keeps saying that an external tool or a connector (MCP server) has disconnected. Ctrl+IA started Claude Code again for every message, and Claude Code began responding while its tools were still connecting, so it considered them disconnected. Now Claude Code stays open between messages and, when it starts, waits for its tools to be ready; if one of them takes too long, turn off Preferences, Agents, “Wait for Claude's MCP tools to connect before each message”.
- Quote in the reply (Ctrl+R) in the formatted viewer always quoted the whole message. With NVDA, the browse mode selection doesn't reach the page, so now it works like this: select the part, press Ctrl+C and then Ctrl+R. If nothing is selected or copied, the whole message is quoted and Ctrl+IA says so. In the text viewer and in the reading pane, Ctrl+R quotes the selection or the paragraph at the cursor, as before.
- Codex: permission requests to use an external tool (an MCP server or a connector) can now be answered. The dialog says which tool it is, what it does and with what data, and offers “Allow once”, “Allow for this session”, “Always allow” (if Codex supports it), “Deny” and “Cancel”. Before, it said “Codex asked for something Ctrl+IA can't show yet; it was rejected”.
- Codex: its new forms are filled in too. If it ever asks for something Ctrl+IA can't fill in, it shows you what it's asking for and lets you reject it, instead of rejecting it without you seeing it.
- Message, user guide and what's new viewer: Escape and Alt+C always close it, also when it is shown formatted (before, Escape did nothing and Alt+C only worked sometimes). Alt+F and Ctrl+F search, and Alt+X and F3 find the next one, wherever you are in the viewer.

## Version 1.3.1 - 2026-10-19

### New

- Account usage limits (Tools, Ctrl+Shift+Y): how much you have used of the 5-hour limit and the weekly limit of Codex, of Antigravity (by model group: Gemini, and Claude and GPT, plus the weekly limit for Gemini 4 Argon) and of Claude Code (the session, the week and, if your plan has it, the week for a model such as Fable or Opus), with the time each one resets. All of them are asked at once, without sending messages or using quota, and it opens in the viewer with a heading per agent. If Codex doesn't answer, the last data it saved is used, with its date. Everything is in Spanish, even if the agent answers in English: for Claude, what is using up your limit is also translated (requests and sessions from the last 24 hours and 7 days, subagents, long context, MCP servers). Antigravity needs its CLI 1.1.11 or later, and Claude Code needs to be signed in with your subscription.
- “Usage and limits” (Ctrl+Shift+U) also shows what you asked with Ctrl+Shift+Y for the session's agent.
- When you close the “Sign in” or “Install” console in Installed agents, Ctrl+IA checks again by itself and tells you how things stand, for example “Codex: signed in as ana@example.com”. You no longer need to press F5.
- Claude's task list with all models: Claude writes down the steps of its work and checks them off as it does them, also with the models with which Claude Code doesn't do it on its own. You see them in View, “Agent tasks” (Ctrl+Shift+J), in the turn status and in Properties. You can turn it off in Preferences, Agents, “Let Claude keep a task list”. It needs Claude Code 2.1.233 or later.
- Properties (Alt+Enter) says how the agent's task list is going.

### Fixes

- The “Initial permission mode” in Agent settings wasn't applied: with “Automatic” in Claude Code, new sessions started in “Ask”. Now “New session” suggests the mode from each agent's settings for the chosen folder (Claude Code, Codex, Gemini CLI and Antigravity CLI), and the session starts in it. If you change folders, the suggestion is updated, unless you chose the mode by hand.
- “Continue here” with a session from the terminal, the app or Codex starts in the initial permission mode from the agent's settings, instead of the usual one.
- Claude Code also has the “Don't ask: deny anything doubtful” mode, the one from its “Don't ask” setting.
- Properties (Alt+Enter) says the name of the permission mode, for example “Automatic”, instead of its key.
- “What the agent knows about you” no longer repeats your Claude settings, skills and agents if the session works in your personal folder, even if the path is written differently or goes through a link.

## Version 1.3.0 - 2026-10-18

### New

- Agents on another computer over SSH: from Windows, with your screen reader, work with the agents and projects of a Mac or a Linux computer. Add the computer in Tools, “SSH computers...” (name, user@address, port, system and, if needed, the path of each agent and your own variables) and choose it in the new “Computer” field of “New session”, with the folder on that computer (for example ~/projects/web). Claude Code and Codex work reliably; Gemini CLI, Antigravity CLI and custom ACP agents work experimentally, and Ctrl+IA warns you about it when you create the session.
- “Check” (F5) in “SSH computers” tests the passwordless connection, which agents are there with their version and whether Claude Code and Codex are signed in, and explains how to fix each problem. “Open a console on the computer” opens a Windows console connected to it, to install the agents and sign in.
- Ollama on another computer through an encrypted SSH tunnel, without opening it to the network (experimental): check its box on the computer and all your Ollama sessions will go to that computer.
- Sessions from another computer say so in the Source column, for example “Ctrl+IA on Studio Mac (SSH)”, and “Continue here” continues them on the same computer.
- Antigravity in the session list: conversations from the app now have their real title, their working folder, their date and how many steps the agent took, and conversations from Antigravity CLI used in a console also appear (source “Antigravity CLI”); you can continue them in Ctrl+IA with “Continue here” (Ctrl+Shift+N): it's the same conversation, not a copy. Ctrl+O opens the right folder in the app.
- Chats from the Ollama desktop app appear in the list (source “Ollama app”): you can read them, search them and continue them in Ctrl+IA with “Continue here”. You can hide them in Preferences, History.
- “Search all sessions” also searches Codex conversations and chats from the Ollama app.
- The session report says how much space each Codex conversation takes.
- The user guide has been fully revised: shorter and clearer, with a new chapter about agents over SSH with step-by-step examples for Claude Code, Codex, Gemini CLI, Antigravity CLI, ACP agents and Ollama.

### Fixes

- When you attach files in a session on another computer, the message says which ones were not sent because they are on Windows, instead of passing paths the agent can't open.
- The alert about an old version of Claude Code explains how to update it: “claude update” in a console and F5 in “Installed agents”.
- Corrected information in the user guide: Gemini CLI no longer supports free accounts or personal subscriptions since June 18, 2026; Ctrl+IA does contact its update server; menus, keys and default values reviewed.

## Version 1.2.1 - 2026-10-18

### Fixes

- Check for updates said “The component that verifies signatures is missing” in the compiled version and didn't let you update. A system file that this component needs was missing; it now ships with the program and the build checks that it is there. If you have 1.1.0 or 1.2.0, install this version by hand once (download the ZIP and extract it over the old one): from then on, updates are automatic again.

## Version 1.2.0 - 2026-10-18

### New

- Agent settings (Tools, Ctrl+Shift+W): change, in an accessible list, the options of Claude Code (settings.json for your user, for the project or only yours in the project), Codex (config.toml), Gemini CLI and Antigravity CLI, more than 190 documented options with their explanation: model, permissions and rules, screen reader mode, animations, sandbox, environment variables, memory, updates and privacy. Space turns an option on or off, Enter changes it with the right control and Delete goes back to the agent's value. When you save, risky changes are confirmed, a backup is made and everything else in the file is kept, including the comments in Codex's config.toml.

## Version 1.1.0 - 2026-10-17

### New

- Groups now open. Organize, “Groups...” (Ctrl+Shift+L) shows the list of groups with how many sessions each one has; Enter opens the group and shows its description and its sessions. Ideal for gathering all the queries of a research project.
- Inside an open group: Enter opens the session; Ctrl+N creates a new session already inside the group; Insert adds several sessions at once with checkboxes and a filter; Delete removes it from the group without deleting it; Ctrl+M moves it to another group; Ctrl+G also adds it to another one; Alt+Up Arrow and Alt+Down Arrow change its order; F2 renames it; Ctrl+F filters; “Sort group by” reorders everything at once.
- Each group has a description or notes, and an agent and a folder for its new sessions (Alt+Enter to edit them).
- Export a whole group (Ctrl+E) to a single Markdown, HTML or text file, with a table of contents and all its sessions in order.
- Groups can be reordered (Alt+Up Arrow and Alt+Down Arrow in the group list).
- “Move to another group...” in the Organize menu and in the session's context menu.
- “New session” has a “Group” field to create the session directly inside a group.
- New Preferences tab, “List reading”: choose what is said when you move left and right (row number, column name, contents) and which columns are read, and in what order, when you move up and down the lists of sessions, messages, groups and sessions in a group, with an example of how a row will sound.
- “Indicators” column in messages: it says whether the agent is asking you something, how many code blocks, links or changed files it contains, and whether the message is long. It is part of the row text, so it also appears in braille. Each indicator is turned on separately.
- New optional “Number” column in messages.
- Relative dates (“5 minutes ago”) or full dates (“17/10/2026 21:39”), whichever you prefer.
- You can remove “Favorite:” from the title and “new reply” from the status.
- Mark a session as finished (Ctrl+D, Organize menu): it no longer appears in “Needs you”, “Working” and “With unread replies”, its status says “Finished” and they are all together in View, Show, “Finished”. Another Ctrl+D reactivates it, and it reactivates by itself if it has activity again.
- “New reply” also in sessions from the terminal, the Claude app, Cowork, Codex and the Antigravity app: they are marked when the agent replies after the last time you opened them in Ctrl+IA.
- “Mark as read or unread” (Ctrl+Q) and “Mark all as read” (Ctrl+Shift+Q), in the Organize menu and in the session's context menu.
- Session report (Tools, Ctrl+I): all sessions with the space they take, how many messages, replies and tool actions they have, and the totals by agent and by source. You can filter it, sort it by size, open or hide a session from it, view it as a document with a heading per session and save it as Markdown or CSV, always without the text of the messages.
- Take sessions to another computer: File, “Export several sessions...” saves the chosen session, the ones in the list, the ones in a group or all of them in a .zip, with or without the tool output; “Import sessions...” brings them in as read-only sessions, marked with the source computer, which you can read and search. Importing again doesn't duplicate: it updates and adds. “Delete imported sessions...” removes the copies.
- New views in View, Show: “Finished” and “Imported from another computer”.
- Ollama: chat with the AI models you have downloaded on your computer, for free and without your messages leaving it. It's chat only (the model doesn't read or change files), and the “Permission mode” says so. Choose the model from the installed ones, with its size; the reply is read while it's being written, Stop cuts it off right away even if the model is loading, attached text files are copied into the message and images reach models with vision. Ctrl+IA saves these conversations so you can continue them another day. Clear alerts if Ollama isn't open, if there are no models or if the model is loading.
- Preferences, Agents: “Show Ollama (local models, chat only)” and “Ollama server address”, in case you have it on another computer.
- Other known ACP agents: OpenCode, Goose, GitHub Copilot CLI, Qwen Code, Kilo Code and Cline. You turn them on in Preferences, Agents, “Show other known ACP agents”. Like the rest, they don't receive the paid API keys you have in Windows.
- The user guide explains how to add any other ACP agent as a “Custom ACP agent”.
- Nothing exists only as speech: each alert also goes to the braille display, even if you have muted Ctrl+IA's speech or chosen “Silent”, and it stays written in a fourth section of the status bar. Three new options in Preferences, Announcements, to decide this.
- Sound scheme: new sounds for when the agent uses a tool, when it changes a file, when it stops and when another session you don't have open finishes. New Preferences tab, “Sounds”, with the volume, the scheme and a checkbox for each sound. F9 turns all of them on or off. Tools, “Sounds...”, lets you hear each one and turn it on or off.
- Your own sounds: copy your WAV files to the custom sounds folder, with the name of each event, and choose the “Custom” scheme. Any missing ones sound as usual.
- Context menus in all lists: also in the results of “Search all sessions”, in the command and repository picker, in the columns dialog, in the viewer's section list and in the new sounds dialog. They open with the Applications key, Shift+F10 or the right mouse button.
- Reading pane (F8): the chosen message appears in full below the message list, without opening it and without anything else being said as you move. Alt+5 takes you to it and F6 moves through it.
- Hide the session list (F7) so the conversation takes up the whole window. Alt+1 shows it again.
- View, “Window layout”: splits the height evenly, with more space for the messages or with more space for the reply box. In small windows, the messages no longer end up shorter than the reply box.
- The area with the focus is highlighted: its title appears in bold and with the Windows selection colors.
- Light, dark or Windows color theme (Preferences, Window tab). The whole application changes at once, including the user guide and formatted messages; with high contrast, the Windows colors always take over.

- “Resend...” in the context menu of your messages: after you confirm it, it sends that message to the agent again (if the agent is working, it waits in the queue). Useful when a turn fails because of the usage limit or a dropped connection; Ctrl+IA reminds you of it when that happens.
- Session permissions (Session, Ctrl+Shift+M): the permission mode explained and the list of what you have allowed “for this session”, in words, with the exact rule and the date. Remove one rule (Delete) or all of them, always after confirming it.
- Codex: “Allow ‘git commit’ with any arguments for this session”. Ctrl+IA saves the rule and answers for you to commands that start that way, letting you know; never to compound commands, commands outside the folder, with more permissions or from interpreters such as cmd, PowerShell or python. Removing it takes effect on the next request.
- Long sessions: when you open them, only the last 100 messages are loaded (Preferences, Messages, choose between 50, 100, 250, 500 or all). The first row, Alt+Home or the View menu load the earlier ones without losing your place. Search, the session lists and export always use the whole conversation.
- If the agent writes something right before asking you, such as a draft to review, the reply dialog shows it in full in “What the agent wrote before”, and the focus starts there.
- In questions with described options, a field below the list shows the chosen option with its full description, even if it is long.
- Add to the running turn (Ctrl+Alt+Enter, with Codex): your message reaches what the agent is doing without stopping it. If it can't be delivered, it is never sent on its own: it goes back to the reply box with the explanation. Turn status says whether confirmation is still missing.
- With Codex, “Send now” stops the turn and then sends your message, just like with the other agents.
- Turn status (Ctrl+Shift+T) says which task on its list the agent is on (“Task 3 of 7: run the tests. 2 done”), and a new option in Preferences, Announcements, announces each task that finishes (“Done: run the tests. 4 of 7”).
- When a turn ends with a code review, Ctrl+IA summarizes it: “Review: 5 findings, 2 confirmed”.
- The session lists (Ctrl+Shift+I) have three new pages, from Ctrl+1 to Ctrl+7: “Agent tasks”, “Subagents” and “Review findings”.
- Agent tasks (View, “Agent tasks...”, Ctrl+Shift+J): the agent's list of steps with their status, pending, in progress or done, and how many it has done in the label. It comes from Claude Code's task list and from the Codex and Gemini plan, also in sessions from other programs.
- Subagents: what the agent assigned to each subagent, how many steps it took and how many files it edited; Enter shows what it did step by step, the files it changed, the commands it ran and its reply. Files changed by subagents now count in “Changed files”.
- Findings from a code review, one per row with its file, line, category, verdict and, after fixing them, their result. Ctrl+R prepares a message in the reply box for the agent to fix the finding, never sending it on its own.
- Changed files: Ctrl+L reads the whole file as it is now, Ctrl+O opens it with its program, Ctrl+E in the code editor, Ctrl+Shift+E shows it in File Explorer and Ctrl+Shift+C copies its contents. If it was rewritten without changes, the row says “no lines changed”.
- Links: the paths to files on your computer that the agent mentions also appear (C:\..., network paths, file:///..., paths in the session folder with their line number), with whether they exist; Enter opens them, and you can also read them, open them in the editor or show them in File Explorer. For safety, programs, scripts and shortcuts are never opened.
- Commands run: new “Result” column (successful, with an error or without a result); Enter shows the command with its output and Ctrl+Shift+C copies the output.
- Codex: in its saved conversations, the session lists now show the changed files with their differences, the commands with their output and whether they failed, and the subagents.

- Automatic updates from xebolax.synology.me/CtrlIA: Ctrl+IA checks when it opens and once a day whether there is a new version, shows you what's new in it and installs it with “Update now”, without touching your data and going back to the previous version if something goes wrong. It only accepts versions signed by the author. You can turn it off in Preferences, General, “Check for updates automatically”.
- Help, “Buy me a coffee if you like my work”: opens the PayPal donations page.
- “About” names the author: Héctor J. Benítez Corredera.

### Fixes

- In sessions from the terminal and the Claude app, “Changed files” didn't show the changes to each file; now it does, and it also counts edited notebooks (NotebookEdit).
- In Codex's saved conversations, the commands on the “Commands run” page no longer have their output stuck to them.

- With Claude Code, the text Claude writes right before a question might not reach the message list; now it is recovered and saved as one more message.
- Single-line fields with long text, such as the title in “Continue here”, opened showing only the end; now you see the beginning, with all the text selected so you can type over it.
- The user guide and formatted messages no longer look dark inside a light window when Windows is in dark mode.
- If the list was showing a group and you rename it, the view follows the new name; if you delete it, it goes back to “All” and tells you, instead of staying empty.
- When you switch to a view with no sessions, Ctrl+IA says “There are no sessions in this view” instead of just “0 sessions”.
- If you sent a message right as you opened a session and the computer was busy, the message could disappear from the list until you opened it again. That no longer happens.
- The logs no longer make something look like a failure when it isn't: if the program closes normally, the Windows warnings that were handled by themselves are marked as non-fatal, and an agent that Ctrl+IA closes appears as “stopped by Ctrl+IA”.

## Version 1.0.0 - 2026-10-17

### New

- First version of Ctrl+IA: a single window, accessible with NVDA and JAWS, to chat with the AI coding agents you have installed on your computer.
- Supported agents: Claude Code (Anthropic), Codex (OpenAI), Antigravity CLI (Google) and Gemini CLI. Optionally, the ACP adapters for Claude Code, Codex and Antigravity, which you turn on in Preferences, Agents.
- Custom ACP agents: add any other ACP-compatible agent from Tools, “Custom ACP agents...”.
- Ctrl+IA uses the subscription you already have with each service and refuses to use Claude API keys, which are billed by usage, unless you allow it in Preferences.
- Main window in three areas: session list, message list and reply box. F6 and Shift+F6 move through them; Alt+1, Alt+2 and Alt+3 take you to each one; Alt+4 reads the status bar.
- A single session list with the sessions created in Ctrl+IA and those from other programs: Claude Code in the terminal, the Claude desktop app, Cowork, Codex and the Antigravity app.
- Views in the View, Show menu (needs you, working, unread, favorites, by agent, by source, hidden, archived and by group), six ways to sort, text filter with Ctrl+F and columns to your liking.
- Column navigation in all lists: Left Arrow and Right Arrow, and Ctrl+1 to Ctrl+9 to read a specific column.
- “New session” dialog (Ctrl+N) with agent, folder, isolated copy on a new git branch, title, model, effort, permission mode and first message. With Codex and Antigravity, the model list is requested from the agent itself.
- “Continue here” (Ctrl+Shift+N): continue in Ctrl+IA a session from another program with its whole conversation.
- Clone a GitHub repository and start working on it from the File menu.
- Sending with Ctrl+Enter, message queue while the agent is working, “Send now” (Ctrl+Shift+Enter) and “Stop” (Ctrl+.).
- Attach files and images, and paste images with Ctrl+V in the reply box.
- Agent slash commands and skills (Ctrl+/) and reusable message templates (Ctrl+Shift+P).
- Dialog to answer the agent (Ctrl+Shift+A): permissions, questions and plans, with the full details and a harmless option on Enter.
- Antigravity: an alert for each denied action with the “Allow and retry” option, and an editor for its permission rules.
- Options for each session (Ctrl+Shift+O): title, model, effort and permission mode.
- Turn status (Ctrl+Shift+T), context usage and account limits (Ctrl+Shift+U), and alerts when they get close to the maximum.
- Reading messages formatted or as plain text, search within the session (Ctrl+F, F3) and across all sessions (Ctrl+Shift+S).
- Session lists: code blocks, links, changed files with their differences and commands run, to view, copy or save.
- Live tracking of Claude Code sessions open in other programs.
- “What the agent knows about you” (Ctrl+Shift+K): each agent's instruction and memory files, to view, edit or create them.
- Organization: rename, favorites, hide, delete, groups and export to Markdown, HTML or text.
- Configurable speech alerts, sounds, Windows notifications, notice history (Ctrl+Shift+H) and quick speech muting (Ctrl+Shift+V).
- “Installed agents”: checks which agents you have, installs them and opens their sign-in.
- Preferences in six tabs: General, Agents, History, Messages, Announcements and Advanced.
- Help in the program: user guide (F1), keyboard shortcut list (Ctrl+F1), what's new and help for the focused control (Ctrl+H).
- Portable version: everything is saved in the data folder, next to the program. It includes a diagnostic package without personal data for reporting bugs.
