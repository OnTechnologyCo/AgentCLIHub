# AgentCLIHub

**Unified workspace for AI coding agent CLIs**

Run your coding agents in one place and carry conversations and work between them.

[한국어](README.md) | **English**

A **Windows desktop app for running multiple Claude Code CLI, OpenAI Codex CLI, and Google Antigravity CLI sessions in tabs**.

It runs the real CLIs inside ConPTY (a pseudoconsole) and renders their output with xterm.js, like VS Code's integrated terminal. Slash commands, plan mode, approval prompts, MCP, and skills work **as they do in a normal terminal**. The app does four things:

1. Selects the CLI, working directory, and launch arguments.
2. Renders its screen.
3. Sends a turn from the bottom input box to the CLI, including attachments.
4. Lists previous conversations and lets you resume one.

## A folder means the working directory, not the conversation archive

The folder selected under **New conversation (＋ 새 대화)** is the **CLI's current working directory (CWD), or project root**. Conversations are not stored there.

| Item | Location |
|---|---|
| Selected folder | Files the CLI reads/edits; it automatically reads `CLAUDE.md` (Claude) or `AGENTS.md` (Codex). |
| Conversation history | **The CLI's own home**: `~/.claude/projects/<folder>/<session>.jsonl` or `$CODEX_HOME/sessions/<date>/rollout-*.jsonl`. |
| App settings | `%LOCALAPPDATA%\AgentCLIHub\settings.json`: open tabs, models, permissions, CLI paths, and bookmarks. |

**Pasted images and 📷 screen captures** are saved under `<folder>\.agentclihub-attachments\`. Clipboard images have no path to send through stdin, and the CLI cannot read outside its working directory without `--add-dir`. Files selected with 📎 are passed by path without writing a copy.
When **handing another CLI's conversation to Antigravity**, the app writes a handoff file under `<folder>\.agentclihub-handoff\`. Keep it while using that conversation: tab restoration and later transfers use it too.

## Interface

The top row contains New conversation, Resume, browser bookmarks, conversation tabs, and Settings. The selected CLI terminal occupies the main area. File/capture controls, the turn input and Send button, and the log are below it. Account usage (five-hour, weekly, and monthly windows, plus time to reset) remains visible at the bottom.

- **One tab = one CLI process = one folder.** Tabs can use different CLIs, labeled `CC`, `CX`, or `AG`. Status dots: green = running; red = ended; gray = starting.
- **New conversation:** Choose **Claude Code, Codex, or Antigravity**, then a folder, to start from scratch in a **new tab**. Choose the CLI each time rather than fixing one globally. The picker shows that CLI's configured model, effort, and permissions. Missing CLIs are disabled with a reason. The last selection receives focus: Enter repeats it; ↑/↓ move, 1/2 select directly, and Esc closes. Selecting the same folder still creates a new tab; use Resume to continue.
- **Resume (↻ 이어하기):** Shows history for all three CLIs, newest first, with the first message, time, and folder. A selection resumes in a **new tab** using `claude --resume <id>`, `codex resume <id>`, or `agy --conversation <id>`.
- **Settings (⚙ 설정):** Interface language, **Startup (launch at Windows sign-in)**, **System tray (start in tray / close to tray)**, **Telegram remote (persistent bottom quick bar & `/menu` dashboard for tabs, screen keys, usage, schedules, and settings)**, **Scheduled tasks (repeat every minute or by cron)**, separate per-CLI model, effort, permissions, executable paths; browser bookmarks; and login options (guard Claude login, retain login, save passwords, clear saved login). Setup also offers an optional startup task, and uninstall cleans up the startup registry entry.
- **Usage strip:** Always visible, including in Settings and browser tabs, so remaining Claude/GPT/Gemini quota is visible before picking a CLI. The active tab's account has a green border; usage turns yellow at 60% and red at 85%. Unavailable readings show `—`, with the reason on hover. Accounts for uninstalled CLIs are omitted.
- **Bookmarks:** Top-row buttons open addresses in **in-app browser tabs**. Add/remove any number of names and URLs in Settings; list order is button order. Hide retains the URL but removes the button. Browser profiles preserve login/SSO across app restarts. **Session-cookie sites** such as internal GitLab require Settings → Browser login → Keep login (enabled by default). Cookies with expiry times, such as Jira's, already persist normally.
- **Tab context menu:** Rename (also double-click), reset name, close, or close all other tabs. CLI tabs also offer **Continue with another CLI/account**, open folder, and copy path; browser tabs offer copy URL and reload. Names persist across restarts; clearing restores the automatic folder/document title.
- **Multiple accounts:** Add and authenticate accounts per CLI under Settings → Accounts. When one quota is exhausted, use the tab context menu to continue **in the same tab** with another account/CLI. Additional-account tabs include its name beside the badge, such as `CC Company`.
- **Tab ×** also terminates that tab's CLI.
- Restarting the app **restores the previously open tabs**, each through a resume operation.

### Interface language (1.7.0)

Select **한국어 / English** under Settings → Interface language (화면 언어). The choice applies immediately, saves automatically, and survives restart. Settings without a language default to Korean. It applies to menus, settings, accounts, conversation lists, transfer dialogs, and app-provided file/capture guidance. CLI output, conversations, user names, and entered values are not translated. Standard Windows dialog buttons and external websites follow their own language settings.

### Antigravity CLI (1.6.0)

New conversation → **Antigravity** → working folder launches `agy` in the built-in terminal. Existing CLI authentication is reused; if not authenticated, follow the terminal instructions. Executable discovery checks PATH for `agy.exe`, `.cmd`, `.ps1`, or `.bat`, then the official Windows path `%LOCALAPPDATA%\agy\bin\agy.exe`, then PowerShell. The `antigravity` IDE launcher is not used. Installed Git's `bin` path is added to the child environment to locate Git Bash for Windows tool execution.

- Antigravity has independent executable path, model, effort (`low/medium/high/max`), and permissions. Empty values follow CLI settings. Model/effort flags were verified with CLI 1.2.14; older versions may need updating. Since 1.6.2, models appear in a selector. Opening Settings runs the official [`agy models`](https://antigravity.google/docs/cli/headless/#select-a-model-effort-or-agent) command in the background. Select a display name; the CLI receives the ID. Reload refreshes immediately; direct input remains available. Query failures/list changes do not erase saved values.
- Permissions: CLI default, `--sandbox`, or `--dangerously-skip-permissions`. A custom PATH wrapper can apply its own options.
- Resume reads `~/.gemini/antigravity-cli/history.jsonl` and `cache/last_conversations.json`, showing only entries whose conversation `.db` or `.pb` remains. A selection opens with `--conversation <ID>`. Restart restoration uses `--continue` for the folder's latest conversation. Handoff tabs locate the session that received the handoff file.
- Since 1.7.0, **Continue with another CLI/account** supports transfers both ways with Claude/Codex. A handoff to Antigravity uses the configured model to read the file, acknowledge it, and wait for the next request.
- Add Antigravity accounts under Settings → Accounts. Follow the native Google sign-in instructions in the terminal, then use `/exit` after signing in. Check quota in the bottom `Gemini` usage strip or with each CLI's `/usage`. Built-in browser, pet, and app settings instructions are provided to Antigravity via the `~/.gemini/config/skills/agentclihub/SKILL.md` global skill.

Official guides: [installation/login](https://www.antigravity.google/docs/cli/install/) and [resume](https://www.antigravity.google/docs/cli/commands/resume/).

### Continue with another CLI/account

When an account's five-hour, weekly, or monthly limit is reached, transfer the conversation to **another account/CLI with available quota**. Tab context menu → Continue with another CLI/account → picker (first message, per-account usage, transfer method) → Enter. The tab's name, position, and folder stay; only its CLI changes.

| Transfer | Method | Prior conversation |
|---|---|---|
| Claude Code A → Claude Code B | `claude --resume <id>` using the same conversation file via B's config directory; shared `projects` | **Unchanged**, including tools and thoughts |
| Claude Code → Codex | Convert to a **new conversation** in Codex format, then `codex resume` | Requests, answers, tool calls/results as text |
| Codex → Claude Code | Convert to a **new conversation** in Claude format, then `claude --resume` | Same textual transfer |
| Codex A → Codex B | New converted conversation in B's home, then `codex resume` | Same textual transfer |
| Claude Code / Codex → Antigravity | New conversation reads the working-folder JSON handoff using `agy --prompt-interactive` | Requests, answers, and tool history as context |
| Antigravity → Claude Code / Codex | CLI text history converted to a new target-format conversation | Original handoff plus subsequent requests, answers, and tools |

**Account storage differs by CLI.**

- **Claude Code:** Each extra account gets a separate config directory: `CLAUDE_CONFIG_DIR=%LOCALAPPDATA%\AgentCLIHub\accounts\<id>\`. Run normal `claude auth login` there. When adding an account, choose claude.ai subscription (Pro/Max/Team/Enterprise), company SSO (`--sso`), or Console API billing (`--console`). Only login files (`.credentials.json`, `.claude.json`) are separate; default authentication remains unchanged. **`projects` (history/automatic memory), `file-history`, `plugins`, `skills`, etc. are shared through junctions**. At launch, `settings.json` and `CLAUDE.md` are synchronized from the default folder. User-scope MCP servers are inside `.claude.json`; their list is supplied separately using `--mcp-config`. Only initial setup writes onboarding completion and the default account's trusted folders; thereafter only Claude writes that account's `.claude.json`. Full permissions allow usage queries. Alternatively use `claude setup-token`'s one-year inference-only token through `CLAUDE_CODE_OAUTH_TOKEN` under Token. Normal authentication takes priority when present.
- **Company accounts:** Add Team/Enterprise through a claude.ai company email or SSO; add API-billed organizations through Console. Claude obeys managed `forceLoginMethod`/`forceLoginOrgUUID` policies on this PC. For example, `forceLoginMethod: console` blocks claude.ai login and setup-token.
- **Codex:** `auth.json` cannot be replaced by an environment variable, so each account has a separate **`CODEX_HOME`**, also under `%LOCALAPPDATA%\AgentCLIHub\accounts\<id>\`. On each launch, synchronize `config.toml` while retaining folders trusted only by that account, and synchronize `AGENTS.md`. Share `skills`, `plugins`, and sandbox directories (`.sandbox*`) through **junctions**. Separate sandboxes would make that account create a new sandbox, potentially changing the same Windows sandbox user's password and breaking the default account. **Never copy `auth.json`**: refresh on one side invalidates the other.

**Conversation conversion (`Transcript.cs`)** never alters the original; it always creates a **new file with a new ID**. Tool calls are rendered as text using Codex's external-agent markers (`[external_agent_tool_call: X] … [/external_agent_tool_call]`). A preamble records origin, marker meanings, and source path.

- Claude history is reconstructed backward through `parentUuid`. Rewound/discarded branches are excluded. At `/compact` boundaries, start from the summary, jumping from the retained segment's start to it. Parentless hook attachments written during resume reconnect to preceding history instead of ending traversal. Parallel-tool results are matched by call ID, because sibling results would be missed by chain traversal alone.
- Codex reads only what the model saw (`response_item`). Reasoning and remote compaction are **ciphertext bound to the issuing account**, so they are not transferred; even Codex → Codex is conversion rather than copying. Use the pre-compaction original text remaining in the file.
- Antigravity reads requests, responses, and tools from `brain/<id>/.system_generated/logs/transcript.jsonl`; its binary conversation database is not modified. If text is absent/unreadable, stop the transfer and retain the tab. For conversations started by handoff, include the original `.agentclihub-handoff` content too.
- Above 160,000 characters, preserve the opening summary and **first request**, trim the middle, and record omitted counts and the source path.

**Finding the current conversation:** Do not trust only the launch ID: `/clear` and `/resume` can change it. Choose the most recent history written since the tab started, excluding IDs held by **other tabs in the same folder**. The picker displays the first message for confirmation. Antigravity prioritizes a known session ID; handoff tabs locate the session receiving their handoff file.

**Failure preserves the tab.** Stop the old CLI only after conversion succeeds. For Claude's same-file resume, wait until the old process fully exits before starting the new one, preventing concurrent appends.

**Account login:** Settings → Accounts → Add account immediately opens a login tab (`claude auth login` in that config directory or `codex login` in that home). If browser approval displays a code, paste it into the terminal's `Paste code here`. The login page opens in an **InPrivate in-app tab**, visibly labeled, using a fresh session to prevent approval by an already signed-in claude.ai/Google account. Closing destroys that session; InPrivate/login-popup tabs are not restored after app restart.

**Login popups:** Browser `window.open` calls (Google, Microsoft, or company SSO) open as **new tabs with the opener preserved** through WebView2 `NewWindow`. Through 1.5.1, reopening only the URL lost the opener; the popup authenticated but could not return results, leaving a blank screen (claude.ai's Continue with Google is a popup). Self-closing popups close only their tab and return to the original tab. **WPF WebView2 normally closes its containing window on `window.close()`**, assuming one WebView per window; with all tabs in one main window, that would exit this app. The app removes that built-in handler per tab and rejects that close route at the main window if removal fails.
Token → Open setup-token reads the token displayed in the terminal, strips wrapped borders/control characters, and joins lines. Manual paste is offered if parsing fails. **An already signed-in browser account will approve the login**; log out or switch first.

A transferred tab restores **the same account** after restart (`Tabs[].Account`). Resume includes histories from Codex account homes and launches the selected account. New conversation offers a row per account.
The usage strip has one cell per account (`Claude`, `Claude·Company`, `GPT`, `GPT·Personal`, `Gemini`, `Gemini·Company`). Claude uses that config directory's credentials without refreshing them; an idle account may show `—` until launched. Setup-token and Console accounts show `—`. If Codex history has no reading, query the same client endpoint, `chatgpt.com/backend-api/wham/usage` (**not a public API**). Antigravity accounts appear under `Gemini` and query 5-hour and weekly Gemini quota via the official non-interactive `agy --print "/usage" --output-format json` command.

### Input

| Action | Method |
|---|---|
| Send a turn | Type and press Enter or Send |
| Newline | Shift+Enter |
| Attach file | 📎 inserts the path into the text for the CLI to read |
| Paste image | Ctrl+V in the input or terminal (capture → paste) |
| Capture screen region | 📷 dims/freezes the screen; drag a region to attach the cropped image. Esc/right-click cancels. |
| Context menus | Inputs/settings: cut/copy/paste/select all/clear; terminal: copy/paste/select all/clear screen; log: copy all |
| Copy terminal text | Select then Ctrl+C; without selection it sends the normal interrupt. Ctrl+Shift+C always copies. |
| Paste into terminal | Ctrl+V |
| Operate TUI directly | Click the terminal and type; slash commands, arrows, and Esc pass through unchanged. |

## Run

```powershell
git clone https://github.com/OnTechnologyCo/AgentCLIHub.git
cd AgentCLIHub
dotnet build AgentCLIHub.sln
.\src\AgentCLIHub\bin\Debug\net9.0-windows\AgentCLIHub.exe
```

Build a distribution:

```powershell
dotnet publish src\AgentCLIHub\AgentCLIHub.csproj -c Release -r win-x64 --self-contained false
```

**Requirements:** Windows 10 1809 (build 17763) or later (ConPTY was introduced then), .NET 9 Desktop Runtime, Microsoft Edge WebView2 Runtime (usually already on Windows 11), and the `claude` or `codex` CLI you intend to use. Discovery checks process/user/system PATH and conventional install paths; otherwise specify it manually in Settings.

## File layout

| Path | Role |
|---|---|
| `AgentCLIHub.sln` | Solution |
| `src/AgentCLIHub/AgentCLIHub.csproj` | Desktop project |
| `App.xaml(.cs)` | Displays unhandled exceptions in a dialog |
| `MainWindow.xaml(.cs)` | WebView2, tabs, Windows dialogs |
| `ConPty.cs` | Pseudoconsole: pipes, resize, environment overrides |
| `CliProfile.cs` | CLI-specific discovery paths, flags, instruction files, environment variables to remove |
| `CliLocator.cs` | PATH → conventional paths → PowerShell discovery; directly invokes Node for npm wrappers |
| `CliCatalog.cs` | Sole model/effort/permission catalog and validation |
| `SessionStore.cs` | Reads history, including Codex account homes |
| `Settings.cs` | `%LOCALAPPDATA%\AgentCLIHub\settings.json` |
| `TerminalHost.cs` | One PTY per tab; paste/send, output batching, account environment, login tabs/token parsing |
| `Accounts.cs` | Account config/home preparation, synchronization/junctions, DPAPI tokens, safe deletion |
| `Transcript.cs` | Reads CLI histories, writes target formats, finds a tab's current conversation |
| `web/index.html` | Tabs, terminal, input, settings, history |
| `web/vendor/` | Locally bundled xterm.js, addon-fit.js, xterm.css for offline networks |

## Things to know

- **Settings apply to the next conversation.** Existing tabs are already running processes with their original arguments.
- **Models/effort differ by CLI.** Codex supplies `$CODEX_HOME/models_cache.json`; supported effort varies per model (for example `ultra` versus `xhigh`), so changing models changes the effort list. Claude accepts full model names beyond aliases such as `opus`/`sonnet`, even if absent from the list.
- Store independent fields (`ClaudeModel`, `ClaudeEffort`, `CodexModel`, `CodexEffort`). Sharing a field would send Claude's `opus` to `codex -m opus` and terminate it. Legacy settings with one backend/model/effort are migrated on first launch into the selected CLI's fields. The picker initially focuses that CLI, preserving an Enter-only workflow after updating.
- **Permission axes differ:** Claude has `--permission-mode`; Codex has sandbox (`-s`) and approvals (`-a`). They remain separate so displayed settings match the real flags.

- Claude and Codex both use the agent/browser bridge (`agentclihub-browser.exe` ↔ named pipe). Codex runs with a **write-restricted sandbox token**, and elevated mode may use `CodexSandboxOffline/Online`. Pipe access is expanded only to the current user, `CodexSandboxUsers`, and **the current logon SID**. Every request must also carry `AGENTCLIHUB_BROWSER_TICKET`, freshly generated for each app launch and injected only into its terminals: outside Codex sessions may share the sandbox account/SID. Wrong tickets are rejected and logged as warnings.
- Browser guidance is added through Claude's `--append-system-prompt-file` or Codex's `$CODEX_HOME/agentclihub.config.toml` `developer_instructions` plus `-p agentclihub`. This TOML basic string **must escape backslashes**. Through 1.4.0, `\P` in `C:\Program Files\…` broke Codex configuration loading.
- **A new folder triggers the CLI's trust prompt.** Answer with arrows/Enter in the terminal; the app does not decide for you. Codex 0.155 asks even when `-a`/`-s` are supplied.
- After granting folder trust, a PC without a chosen Windows sandbox can show **Set up sandbox**. Completing it overrides **that session's** permissions with Codex defaults (on-request/workspace-write), after the app's arguments. Close/reopen the tab to use configured permissions; the sandbox choice is retained. The first Codex tab on such a PC logs this explanation once.
- **Codex launched with `-p agentclihub` writes trust, sandbox choice, and `/model` to `agentclihub.config.toml`, not `config.toml`.** Through 1.5.2 the app rewrote the whole file each launch (each account-tab launch for account homes), losing these choices and repeatedly prompting on other PCs. Since 1.5.3 only `developer_instructions` is merged; other content stays. If `.sandbox/setup_marker.json` proves elevated setup but no selection exists anywhere, restore `[windows] sandbox = "elevated"` to recover a value erased by the older app.
- **Forced app termination can leave CLI children running.** Normal window closing cleans them up. If needed, terminate remaining `claude.exe`/`codex.exe` in Task Manager.
- **Codex elapsed-time updates freezing until a click (1.5.4 compatibility handling):** Reproduced with Codex 0.159.3/ConPTY: output itself stops without input, so repainting is insufficient. After 500 ms without output, send terminal FocusIn (`CSI I`) only to the visible Codex tab that requested focus reporting. Suppress during normal output, other tabs, Settings/pickers, login, after exit, or when the app is inactive. At most twice per second; retain input focus and drafts.
- **Codex executable discovery improvements (1.6.1):** With no manual path, first run PowerShell `Get-Command codex` and launch in the same profile environment. Resolve official `bin → current → releases/<version>` links to the actual `codex.exe` each time. If PATH/link folders are missing, check `CODEX_HOME` or default `~/.codex` for `packages/standalone/current` and `auto-update-version`. Do not persist an automatically resolved version path. Log selected path/discovery method, and Windows error number/message on failure. A valid manually specified path remains first priority.
- **Codex auto-discovery and repeated output fix (1.5.5):** Refresh user/system PATH even when the CLI was installed after app startup, then check official/npm locations and PowerShell `Get-Command`. npm uses `node + bin/codex.js`; other `.cmd`/`.ps1` launch through PowerShell. Empty settings paths trigger discovery each time; a fixed `releases/<version>/bin/codex.exe` stays on that old version. Leave the field empty to follow updates. Log opens as an overlay without resizing the terminal; resize events are batched for 200 ms and only the final size is sent. Codex receives `tui.alternate_screen=always` and `tui.fullscreen_transcript=true` (measured with 0.159.3), without editing user configuration. Older CLIs lacking fullscreen transcript support need updating.

## Verified behavior (measurements)

The following were actually run on the development PC; these are the original project's recorded results, not new tests performed during this translation.

- `dotnet build`: zero warnings/errors.
- PATH discovery found both `claude.exe` and `codex.exe`.
- Codex effort lists genuinely differed: `gpt-5.6-terra` through `max,ultra`; `gpt-5.5` through `xhigh`.
- Claude Code TUI rendered through ConPTY: truecolor SGR, cursor motion, OSC-8 links, and trust prompt.
- Codex TUI rendered: `╭─ >_ OpenAI Codex (v0.152.1) ─╮` banner, working folder, input prompt, synchronized output (`?2026`), and cursor-shape control.
- `term.in` answered trust and started a session. Bottom-input turns submitted as bracketed paste plus CR; the CLI answered “1+1? Number only” with `2`.
- Folder selection created tabs; history selections resumed via `--resume <id>` in a new tab; closing terminated only that CLI; startup restored tabs using `--continue`. Transcript inspection confirmed resumed context.
- Settings rendered CLI, model, effort, permissions, and discovery status.
- Bookmarks migrated old fixed fields (such as JiraUrl) to a list; add/delete/order/hide updated the top row immediately; saving used only `Bookmarks`, removing old keys.
- 📷 capture froze the combined two-monitor desktop; a 500×250 selection matched the crop, which appeared with preview in attachments.
- Internal GitLab's `_gitlab_session` session cookie survived restart, even without opening tabs. Disabling retention deleted `session.dat`.
- Context-menu Paste preserved Korean text through host clipboard access. Terminal menus correctly ignored xterm's hidden textarea. Renames persisted as `Name` in settings.json.
- Agent browser `shot` activated an offscreen tab before capture and continued processing afterward; previously it deadlocked the bridge until app restart.

**Per-conversation CLI selection:** Host checks used a harness linked to original files (33 cases); headless Edge/fake host used real mouse/keyboard input (60 cases).

- Legacy `Backend=claude_code`, `Model=opus`, `Effort=max` migrated to `ClaudeModel`/`ClaudeEffort` and removed old keys; Codex migrated to its own fields; new fields won in mixed files.
- Each launch used only its own settings: filling Claude fields did not add arguments to Codex, and vice versa.
- Picker preserved host order, last-CLI focus, arrow cycling, Enter/1/2 selection in `tab.new`; Esc/outside click sent nothing. Double-click did not immediately close it. Missing CLIs were disabled. Native browser content hid while open and returned on close.
- Settings had separate CLI cards; Codex model changes updated its effort list. Saving included per-CLI fields and `GuardClaudeLogin`, without old keys.
- Usage remained visible in Settings/browser tabs, highlighted only the current account, and changed color at 60/85%.

**Resume and restart:** Command lines generated from read-only access to actual settings/history (51 Claude, 9 Codex conversations) were accepted by installed Claude 2.1.270/Codex 0.154.0 with `--version` appended to validate arguments **without opening sessions**. Accepted forms included `claude --resume <id> --model opus --effort max --permission-mode bypassPermissions --append-system-prompt-file …`, `claude --continue …`, `codex resume <id> -p agentclihub`, `codex resume --last …` (only with folder history), and fully specified Codex model/effort/sandbox/approval flags. Version 1.3.1 incorrectly passed Claude's `opus/max` fields to resumed Codex because fields were shared. UI checks covered a 60-item history, filtering, selected IDs in `tab.resume`/`term.start`, Esc/Close, and native browser hiding.

All permission choices were passed to installed CLIs. Claude accepted all six; **Codex 0.154.0 rejected `untrusted` approvals**, exit 2 (`invalid value 'untrusted' for '--ask-for-approval'`). It was removed from choices and filtered from saved legacy values to avoid immediate tab exit.

**The `--version` test's limitation:** It checks arguments but **does not read the `-p` profile**, missing 1.4.0's `agentclihub.config.toml:10:5: missing escaped value`. Configuration-loading checks in 1.4.1 covered:

- `codex -p agentclihub mcp list`: the old file reproduced the user's error; the corrected file loaded. Python `tomllib` round-tripped guidance exactly, including `"""`, `'''`, trailing backslashes, and unmatched CR.
- `codex -p agentclihub debug prompt-input`: guidance appeared with the developer role and intact paths.

**Codex browser bridge:** A fake app linked to the actual new bridge code exposed tab `FAKE-TAB-7Q`.

- The helper ran under `codex sandbox` (elevated/unelevated): old 1.4.0 permissions produced access denied; corrected permissions passed. Token inspection identified restricted write tokens whose restricting list contained account/logon SID/Everyone rather than just groups.
- Missing/wrong tickets were rejected inside and outside the sandbox, with warnings.
- One **actual `codex exec`** read the guidance, ran `agentclihub-browser.exe tabs` inside the sandbox (175 ms), and answered `FAKE-TAB-7Q`, confirming bridge/ticket environment reached the shell.
- The trimmed helper actually shipped in 1.4.1 gave the same result.

**Account transfer (1.5.0), Claude 2.1.278 / Codex 0.155.0:**

- `CLAUDE_CODE_OAUTH_TOKEN` precedes stored login: an invalid token returned `401 OAuth access token is invalid`; status showed `authMethod: oauth_token` without mixing the default email/plan.
- **Codex → Claude:** An actual Codex history with 28 tool calls was converted and opened using `claude -p --resume <new-id>`. Questions about the first request, previous tools, and origin were answered correctly.
- **Claude → Codex:** Actual history (3 user messages, 195 tool/result pairs) converted and opened with `codex resume <new-id>` in a pseudoconsole with temporary status DB. Previous conversation rendered and waited for input; IDs absent from the DB were found by filename.
- Claude config-directory checks (1.5.1): login opened the claude.ai full-permission URL/code entry; prepared account status showed no login, while default stayed `claude.ai · max`. The default caveman plugin and junction-shared histories were visible. Console detection (`primaryApiKey`), initial-only onboarding/trust writes, untouched account `.claude.json` thereafter, and user MCP via `--mcp-config` were checked. Deletion preserved default `projects`, `plugins`, `skills`, and `file-history`. `mklink` failed with slash paths; normalizing paths fixed it.
- Login popups (1.5.2, reported blank screen after Google login): fresh-profile Edge confirmed Continue with Google opens an **opener-linked popup**. The CLI's BROWSER URL used `redirect_uri=http://localhost:<port>/callback`. A real WebView2 runtime-153 test window linked to `BrowserHost.cs` exercised 34 simulated popup checks: cookie creation, opener postMessage, self-close, NewWindow linkage, hidden-origin result delivery, original-window survival, cookie visibility in normal/InPrivate modes, and bidirectional profile isolation. Reattaching the built-in handler still met the main-window guard; the old implementation reproduced missing opener/results. The first test revealed WPF's whole-window closing behavior. The helper sent `open <url> --private` only for login tabs through a fake bridge; UI showed InPrivate and returned to the opener rather than the last tab.
- Prepared Codex account homes reported `Not logged in` (no default credential leak), loaded default settings/MCP with `mcp list`, and included guidance in `debug prompt-input`.
- Account deletion removed only junctions (`skills`, `plugins`, `.sandbox*`); **default-home file counts remained unchanged**, including sandbox secrets.
- Real history parsing recovered 196/196 parallel Claude results (chain-only parsing missed 28), started a five-compaction conversation from its summary, and continued past parentless resume-hook attachments. Checked Codex 0.155 remote compaction/omitted AGENTS/developer guidance, legacy imported history, and 0.152 TUI logs. The 160,000-character budget retained the first request and final fragment.
- Nine setup-token screen layouts covered wrapping, borders, cursor movement, OSC links, partial screens, and final screens. Tokens were not stored in plaintext. Config synchronization retained account-only trust and was idempotent.
- Headless Edge/fake-host UI checks (66) covered account badges, picker context/usage and same-file versus conversion labels, disabled unauthenticated accounts, keyboard controls/focus during usage refresh, same-tab `tab.switched`, no login-tab menu, account-aware new/resume lists, account-card add/login/password-masked token/name/two-click deletion, and zero page errors.

**Codex ignoring configured sandbox/approval (1.5.3, reported on another PC), Codex 0.155.1:**

- Not reproduced on this PC: exact app arguments (`… -s danger-full-access -a never -p agentclihub`) gave `/status` = `Full Access` for both new and resumed sessions, including histories recorded as read-only/on-request. This PC already had `[windows] sandbox = "elevated"` and trusted folders from separate Codex use.
- Granting trust with `-p agentclihub` demonstrably wrote `[projects.…]` to **`agentclihub.config.toml`**, leaving config.toml unchanged.
- Source inspection (rust-v0.155.1) confirmed trust prompts ignore `-a`/`-s` when no trust_level exists; newly trusted Windows folders without sandbox setup trigger setup; setup overwrites the session with `auto` (on-request/workspace-write); `-p` directs writes to the profile file.
- Merge harness: 27 cases covered 1.5.2 headers, appended trust/sandbox fields, top-level `/model`, `[` lines inside multiline strings, same-name table keys, restore-only-if-absent within existing `[windows]` (not for old switches/dotted syntax), and idempotence. All outputs parsed with `tomllib`. Guidance detection covered empty homes, trust-only, profile choice, legacy switch, and this PC's default home.
- Merging the real profile retained guidance verbatim and trust; actual Codex then started **without a trust prompt** and with `Full Access`.
- The first-time sandbox setup screen on a new PC was not reproduced: this PC was already configured, and resetting it would require changing user config or copying authentication, which was not done.

**Codex elapsed-time updates (1.5.4):** Actual Codex 0.159.3, original `ConPty.cs`, HTML/xterm, and headless Edge used a temporary Codex home and a delayed local Responses server. No actual account/model call; `--no-daemon` avoided a long test-home socket path.

- Previously `Working (2s)` stayed until a click jumped to `Working (15s)`; no ConPTY bytes arrived in between. It was not only a frozen xterm or locked synchronized-output mode.
- Corrected HTML updated elapsed time for over 20 seconds without another click while focus stayed in the bottom input. This is app compatibility handling, not a confirmed root cause inside Codex.
- `python -m unittest discover -s tests -v`: eight browser regression checks passed (Python Playwright + Edge required). Checked signal type/rate, draft/focus retention, suppression during normal output, active-tab distinction, login/start/exit/account switch, disabled focus reporting, hidden/inactive state, Settings/browser/pickers.

**Codex launch/resize (1.5.5):**

- `dotnet run --project tests/HostChecks/HostChecks.csproj -c Release`: checked actual discovered Codex 0.159.3, stale process PATH, deleted explicit paths, precedence, npm test-JS wrappers, generic cmd/ps1, Korean arguments/exit codes, PowerShell discovery/launch, and screen-mode arguments for new/resumed sessions.
- Python unittest: 11 passed; added log-overlay dimension preservation, batching repeated resizes once, and hiding/restoring native browser content while the log opens.
- Actual Codex/ConPTY/HTML/xterm/local test server rendered 50 lines, then handled four window resizes. The fullscreen buffer stayed; history did not duplicate in scrollback; the final response appeared once. Opening the log preserved rows/columns/content, and mouse-wheel history remained available. No real account/model API was used.

**Antigravity integration (1.6.0):**

- HostChecks: 39 passed, covering `agy.cmd` discovery/actual version, stale PATH, Git Bash, new/resume arguments, CLI-setting separation, spaces/quotes/backslashes in model names, permission/effort validation, merged history/cache, and excluding deleted histories.
- Python unittest: 14 passed, covering Antigravity selection/AG badge/send, settings/path selection without altering Claude/Codex paths, resume into Antigravity, and omitting unsupported account-transfer menus. Existing Codex wake/log-overlay/resize checks also passed.
- Actual TerminalHost/ConPTY/bundled HTML/xterm launched discovered `agy.cmd` → PowerShell → Antigravity 1.2.14; recognized existing login, accepted Korean input, retained drafts after resize, and opened help via `term.send` `/help`. The CLI itself updated 1.0.1 → 1.2.14 during testing. A test working directory was used; no model request was sent.

**Codex discovery improvements (1.6.1):**

- 46 host and 14 UI checks passed: PowerShell discovery, two-stage junction resolution, new-file selection after update, version-file fallback for missing links, and preserved Windows launch errors.
- Actual TerminalHost → PowerShell → Codex 0.159.3 → ConPTY → xterm used a separate test home/local response server to check responses, four resizes, and Log. Auto-selected a version-directory path with no repeated conversation output. No actual OpenAI model call.

**Antigravity model selection (1.6.2):**

- 53 host and 16 UI checks passed: 14 models from actual `agy models`, display-name/ID handling, refresh, query failure/cancel, ignoring stale responses, and preserving settings before save.
- Actual CLI 1.2.14 accepted queried ID `gemini-3.8-flash-high` through `--model` and displayed Gemini 3.8 Flash. No model request.

**Antigravity transfers/interface language (1.7.0):**

- 71 host and 23 UI checks passed. Two existing junction-discovery checks were skipped because this environment could not traverse Windows junctions; actual Codex executable discovery through the installed version-file fallback passed.
- Checked bidirectional Antigravity selection, `.db`/`.pb` session discovery, transcript parsing, tool-history retention, preserving original/new turns through repeated handoffs, restoration, and untouched originals.
- Actual `agy.cmd` → PowerShell → Antigravity 1.2.14 → ConPTY/xterm received a test handoff. The model read the JSON and acknowledged the project name `Amber Otter`; that actual transcript was converted back into Claude/Codex histories in a separate test folder. A newline-argument truncation in `.cmd` was found; the initial handoff prompt became one line with a regression check.
- Checked Korean↔English switching, saved-language/first-screen restoration, Korean fallback for invalid values, settings/dialog/error translation, and preservation of model drafts, input, user names, and terminal text.

### Not yet verified

- **Completing an actual Google login inside the app.** Popup behavior used simulated login windows with real WebView2; authenticating/authorizing claude.ai with a real Google account required a user account and was not attempted.
- **Actual second-account login and transfer.** No second Claude/ChatGPT account existed on this PC, so full claude.ai/SSO/Console/setup-token auto-save/account-home `codex login`, followed by a turn on account B, was unverified. Login-page display, simulated-screen token parsing, invalid-token and unauthenticated-folder launches were checked. Default credentials were not copied to test accounts because refresh could invalidate the other login.
- **An actual turn in a converted Codex conversation.** Prior history rendered and input was ready, but the PC's free Codex plan had 91% monthly usage, so no model call was made. Claude's side did complete a real turn.
- **The complete installed-app click-through.** Host and UI were tested separately.
- **Actual browser tabs (Jira/GitLab) controlled from the installed 1.4.1 Codex tab.** The new bridge was tested in a fake app; bridge, helper, guidance, and Codex sandbox were real, but the actual application window/tabs were not.
- **The full new-CLI picker workflow in the installed app**, from picker → folder dialog with CLI name → CLI tab. The development app was running within an installed-app tab; opening another window would share settings.json and restore the current conversation through `--continue`.
- **A real OpenAI-model Codex turn.** Codex TUI send/receive used a local response server, not the actual model service.
- The npm Claude wrapper (`claude.cmd` → `node cli.js`) fallback: this PC had native `claude.exe` and did not take that path.
- Real-conversation attachments (📎 or pasted images): implemented but not tried in an actual conversation.
- Checks used **UI Automation/accessibility trees and PTY byte streams**, not visual inspection. Text/state/processes matched, but a person still needs to inspect colors, spacing, and other visible appearance.

## Public release and licensing

Original code and documentation use the [MIT License](LICENSE), allowing modification, commercial use, and redistribution while retaining notices. Third-party terms remain in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and [licenses/](licenses/).

**Publication status:** the source was made public on 2026-10-10 at the maintainer's request. The current Claude credential backup/storage and direct internal usage API calls remain review items requiring remediation or a verified permitted basis. Read the unresolved items in the [release review](docs/PUBLIC_RELEASE_REVIEW.md). Publication or adding a license does not certify service-term compliance or legal safety.

[Contributing](CONTRIBUTING.md) · [Security reporting](SECURITY.md) · [Legal and service terms](LEGAL.md) · [Local data and privacy](PRIVACY.md)

## 1.8.1 consistent naming and automatic upgrades

The project name is **AgentCLIHub**. Run `AgentCLIHub-Setup-1.8.1.0.exe` to upgrade;
uninstalling the previous version first is unnecessary. The application is `AgentCLIHub.exe`.

Before installation, Setup detects the installed path/version and checks settings and file locks.
Accounts, preferences, and browser storage move from `%LOCALAPPDATA%\LlmTools` to
`%LOCALAPPDATA%\AgentCLIHub`. File hashes and link targets are verified, then settings paths under
the old root are converted. Existing encrypted data and authentication files retain their bytes and keys.

The previous installation directory moves to the new location. After success, legacy executables,
browser helper files, shortcuts, and temporary migration receipts are removed. No old data directory remains.
Cancellation restores the original paths/settings; conflicting destinations and locked files stop the
upgrade without overwriting user data. The original installer AppId avoids duplicate product registration.

Existing project attachments, handoff files, and provider-owned conversation histories retain their
references. Display and installer names, source namespaces, and project directories now use `AgentCLIHub`.
New attachments and handoffs use `.agentclihub-attachments` and `.agentclihub-handoff`.
Codex uses `-p agentclihub` and `agentclihub.config.toml`; its first creation preserves trust,
sandbox, and model choices from `llmtools.config.toml`, leaving the original file intact.
Browser bridge environment variables use `AGENTCLIHUB_BROWSER_*`.
Legacy names remain only where needed to detect older installations/data, read old handoffs,
and decrypt existing credentials and cookies.

Run migration checks with `dotnet run --project tests/MigrationChecks/MigrationChecks.csproj -c Release`.
Run rename compatibility checks with `dotnet run --project tests/RenameChecks/RenameChecks.csproj -c Release`.

## 1.8.2 elevated installer fix

Fixed exit code `-532462766` when the unelevated migration helper could not create its report in
Setup's protected temporary directory. Setup now pre-creates the report and grants write access
only to that file. The helper checks report access before starting data operations and returns a
controlled error if reporting fails. Close the running app and retry with `AgentCLIHub-Setup-1.8.2.0.exe`.

Run report checks with `dotnet run --project tests/InstallerChecks/InstallerChecks.csproj -c Release`.
Installer builds also test the actual published helper with a read-only temporary directory before
packaging. These checks do not modify the user's installation or application data.

## 1.8.5 junction errors and restoring multiple account tabs

- Fixed the **untrusted mount point** error when accessing a Claude account's `projects` junction. History reads, imports and resumes use the physical target path without changing Windows protection, existing links or conversation data.
- Each tab now saves its account, exact session ID and transcript path, then resumes that session after restart. A newer conversation in the same workspace cannot replace it; empty new tabs remain new.
- Concurrent new Codex and Antigravity sessions are distinguished by the processes holding their history files. Ambiguous candidates are not guessed. Session identities are checked periodically and saved before and after CLI shutdown.
- Missing accounts and sessions are not silently replaced with another conversation on the default account.

Update with `AgentCLIHub-Setup-1.8.5.0.exe`. **Older versions did not save per-tab session IDs. If a tab has already restored the wrong conversation, select its original history once through Resume after updating.** Native conversation histories remain intact.

Validation: `SessionChecks` regression tests and `--redirection-smoke` reproduce Windows error 448 and verify transfers/restoration with RedirectionGuard enabled. `tests/codex_ownership_smoke.py <codex.exe>` checks two real concurrent Codex processes; `tests/claude_resume_smoke.py <claude.exe>` checks Claude resuming from a separate home. Both use local response servers with no real account sign-in or paid model request. Build `SessionChecks` in Release before running the Codex check.

## 1.8.4 account management and conversation resume

- Use **Settings → Accounts → Name** to rename default Claude, Codex and Antigravity accounts too. Names persist across restarts and appear in account pickers, tabs, history and usage labels.
- **Add Antigravity accounts**, complete Google sign-in and use `/exit`; then select them for new conversations or transfers.
- Fixed PowerShell CLI discovery parsing after the product rename.
- Extra Antigravity accounts keep sign-in, settings and history under `%LOCALAPPDATA%\AgentCLIHub\accounts\<id>\profile`. They use agy's native file storage for remote sign-in, which may require opening a URL and pasting a code. Default Windows credentials are neither shared nor copied. This behavior was checked with agy 1.4.2.

- Claude account transfers now resume the original transcript by absolute path, including when account history directories are separate or UUID lookup skips a junction.
- History includes account-specific Claude transcripts and excludes subagent transcripts. Missing selected sessions are not replaced with unrelated conversations.
- Open **Resume → right-click a conversation → Continue with another CLI/account… → select an account** to continue in a new tab. A normal click still resumes with the original account.
- Cross-CLI imports into Claude are stored in the selected account's history directory. Login credentials are never copied.

Update with `AgentCLIHub-Setup-1.8.4.0.exe` and restart the app.

## 1.8.3 agent browser tab cleanup

Agent guidance now requires closing task tabs it opened after gathering the required information
or finishing the task, then verifying cleanup with `tabs`. Existing user tabs and tabs explicitly
requested to stay open are preserved. The `open` response includes the tab's `closeCommand`.
Fixed `close` removing the native browser while leaving its tab visible in the UI.
Update with `AgentCLIHub-Setup-1.8.3.0.exe` and restart the app to apply the guidance to CLI launches.



## Pet (1.9.2)

Open **Settings → Pet** to import a transparent PNG/WebP sprite sheet, up to 20 MiB,
exactly 1536×2288 pixels: 8 columns and 11 rows of 192×208 cells. Animated PNG/WebP files are rejected.
A validated static PNG copy is stored in the current user's data directory under `pets/`, so moving the original does not break the pet.

**Import / pet library** opens a thumbnail list. **Add image** adds and selects a new pet while keeping existing pets.
Each entry has **Use pet**, **Replace image**, and **Delete** actions. Replacement preserves its ID, name and the current selection.
Deletion asks for confirmation and removes only that entry's copy. Deleting the active pet selects the first remaining entry;
deleting the last one hides the pet. The library and selection survive restarts, and the existing pet migrates automatically.

| Row (1-based) | State | Frames |
| --- | --- | ---: |
| 1 | Idle | 6 |
| 2 | Move right | 8 |
| 3 | Move left | 8 |
| 4 | Wave | 4 |
| 5 | Jump | 5 |
| 6 | Failure | 8 |
| 7 | Waiting | 6 |
| 8 | Working | 6 |
| 9 | Review | 6 |
| 10–11 | Sixteen look directions | 8 + 8 |

Directions start at 0° (up), advancing clockwise in 22.5° steps through 337.5°.
Required frames start at the left of each row: all 73 must contain a character and transparent background.
All 15 unused cells must be fully transparent. Artistic pose semantics are not automatically validated.
Settings preview every action and direction. Animation advances every 120 ms.

- Visibility, size (50–150%), cursor tracking, and animation save and apply immediately. Hidden by default; enabled on import.
- Click to wave, double-click to jump, drag to move with directional animation. Position persists and can be reset.
- Right-click for all nine actions. With keyboard focus on the pet, Enter waves, Space jumps, and arrow keys move it.
- Choose **Display location → Inside app / Desktop**. Inside app is the default, appears over CLI/browser/settings tabs and follows minimization.
- Desktop mode stays above other windows and remains visible when the app is minimized. Drag it outside the app or onto another monitor; it closes when the app exits.
- Each mode saves its position separately. Off-screen positions are clamped to a connected monitor's work area; Reset position applies to the selected mode.
- Active CLI input/output triggers working, process ready triggers waiting, normal process exit triggers review, and errors/nonzero exit trigger failure.
  Activity falls back to idle after three seconds without an update (four for exit/failure). This is not a detector of actual LLM task completion or approval prompts.
- Invalid imports preserve the current pet. Removing a pet deletes only the app's copy.

New Codex/Claude sessions receive sprite construction rules and registration commands as internal instructions, without a startup announcement or popup.
Agents can run `& $env:AGENTCLIHUB_BROWSER_CLI pet status`, export an editable copy with `pet export <new absolute PNG path>`,
then validate and add their creation with `pet import <absolute PNG/WebP path>`. Use IDs from `pet list` for `pet select <id>`,
`pet update <id> <absolute PNG/WebP path>` and `pet remove <id>`. `pet export <new absolute PNG path> [id]` exports a specific pet.
Other commands include `pet set location desktop|app`,
`pet set size 100`, and `pet set visible on|off`. Image creation uses the agent's available tools; no image generation model is bundled.

Checks: `dotnet run --project tests/PetChecks/PetChecks.csproj -- --ui`, `--web` and `node tests/pet_format_checks.cjs`.

## Telegram remote (1.9.5)

Ask this app's CLI tabs questions from a Telegram bot and get the answers back. It works only while the app is running.
The bot fetches messages from Telegram's servers (long polling), so **no inbound port is opened on this PC** — no router or firewall changes.

Settings → **Telegram remote**

1. In Telegram, send `/newbot` to @BotFather, then paste the token into **Bot token** and save it.
   The token is verified with `getMe` before saving and stored DPAPI-encrypted for this Windows account in `telegram-token.dat` (never in settings.json).
2. Turn **Enabled** on and press **Create pairing code**. The code is single-use and valid for 10 minutes.
3. Send `/pair CODE` to the bot in a private chat. The chat appears under **Allowed chats** and can be revoked at once with [×].

| Command | What it does |
| --- | --- |
| (plain text) | Sent to the selected tab's CLI as one turn. Photos and files can be attached |
| `/tabs` | List open CLI tabs with selection buttons |
| `/use N` | Choose the tab for questions (automatic when only one is open) |
| `/new [folder] [claude\|codex\|antigravity]` | Open a tab. Without a folder, recent folders are offered as buttons |
| `/screen` | Current terminal screen |
| `/file path` | Receive a PC file as an attachment in this chat. Relative paths use the selected tab's folder (up to 50 MB) |
| `/esc` · `/enter` · `/key text` | Send Esc · Enter · text without Enter |
| `/status` | Selected tab and progress |

- Text takes the same path as the input box (bracketed paste + Enter). Unknown `/commands` (`/compact`, …) go to the CLI;
  for a CLI command with the same name as a bot command, use two slashes, e.g. `//help`.
- Photos, documents, videos, audio and voice messages are downloaded into the tab's `.agentclihub-attachments\telegram\` folder and attached by path (Telegram bot limit: 20 MB). Captions go to the CLI as prompt text, never as bot commands.
- Send `/file result.pdf` or `/file "D:\work folder\result.pdf"` to receive the original PC file as an attachment (up to 50 MB).
  You can also ask the agent to send a result file to Telegram; it uses `settings telegram send-file <absolute file path> [chatId]`.
  The recipient can be omitted with one paired chat. With multiple chats, specify a recipient from `settings telegram status` → `chats`.
  Successful delivery returns `sent`, `chatId`, `messageId` and `fileName`.
- While working, one message is updated with recent tool calls (last 8) and elapsed time. When done, the **text after the last tool call**
  of this turn is sent from the session transcript (jsonl). Long answers are split.
- Completion requires all three: 2.5 s without terminal output, no `esc to interrupt` on screen, and the transcript's last item being answer text.
  If no transcript is found, the screen text is sent after 15 s.
- Approval/choice prompts (numbered lists with a `❯`/`›` cursor) arrive with the screen excerpt and option buttons. Pressing a button
  **re-checks that the same prompt is still on screen**, then selects it with arrow keys + Enter; if the screen changed, nothing is chosen.
- Only private chats are accepted (groups/channels are ignored). Messages queued while the app was closed (older than 60 s before start) are not run;
  the chat is told once. Pairing codes are single-use and invalidated after 5 wrong attempts. Unpaired chats only get a pairing hint, at most every 10 minutes.
- Tabs opened with `/new` use the default account. Running the same bot on two PCs makes Telegram reject one of them (409) — enable it in one place only.

**Caution**: a paired chat can drive the CLIs on this PC. Approval prompts come to Telegram as buttons, but with a no-approval permission setting
file edits and commands run remotely right away. Revoke chats you no longer use.

Checks: `dotnet run --project tests/TelegramChecks/TelegramChecks.csproj`. A fake Bot API and fake app cover pairing, question to final answer,
approval buttons, stale-message blocking, revocation, file uploads/downloads, size limits, transfer errors and cancellation. No real Telegram, settings file or CLI is used.

## Scheduled tasks (1.9.7)

Send a prompt to a CLI tab at set times and collect the result. Tasks can repeat **as often as every minute**. They run only while the app is open
(turn on launch at Windows startup to keep them going after sign-in).

Settings → **Scheduled tasks** → **＋ Add schedule**

| Field | Choice |
| --- | --- |
| Prompt | Text sent to the CLI as one turn at the scheduled time |
| Send to | **Open a new tab** (folder · CLI · account · model · reasoning effort; keep or close the tab afterwards) or **An open tab** (the name shown in the tab bar — custom name or folder name) |
| Repeat | **Fixed interval** (every N minutes/hours, 1 minute to 7 days) · **Daily** HH:MM · **Weekdays** + HH:MM · **Once** (date and time) · **Cron expression** |
| Telegram notification | Sends the final answer to your paired Telegram chats when done (requires Telegram remote) |

- Cron uses the standard 5 fields (`minute hour day month weekday`) with `*`, `*/n`, `a-b`, `a-b/n`, `a,b` and English names (`MON`, `JAN`); weekday 7 is Sunday.
  When both day and weekday are restricted, either one matching is enough (as in Vixie cron). Examples: `*/10 * * * *` (every 10 min), `0 9 * * 1-5` (weekdays at 9:00).
- The editor previews the **next three runs**. Times are this PC's local time. "Every N minutes" counts from when the task was saved.
- **Overlaps wait.** If the previous run is still going when the next time arrives, that run is noted once and starts right after the previous one finishes —
  only once, however many times pass meanwhile. Runs missed while the app was closed are not replayed at startup.
- New tabs open **in the background without taking over your current view** (tab name `⏰ task name`). Choose [Continue in same tab] to keep reusing the same conversation tab across runs (reopens if closed), or [Close tab when done] for short-interval fresh runs —
  tabs are closed only on success; failed ones stay open for inspection.
- Completion works like Telegram remote (quiet output, no `esc to interrupt`, the transcript's last item is answer text). Approval/choice prompts
  are reported in the log (and Telegram, if enabled) and the run waits for you. A run with no working indicator and no prompt for 60 s is treated as finished.
- Results go to the **Run history** below (latest 100, `%LOCALAPPDATA%\AgentCLIHub\schedule-history.json`); click a row for the final answer or error.
  [Run now] runs once regardless of the schedule. Task definitions live in `Schedules` in settings.json.

**Caution**: with a no-approval permission setting, scheduled prompts edit files and run commands unattended.

Checks: `dotnet run --project tests/ScheduleChecks/ScheduleChecks.csproj`. Covers cron/next-run calculation and validation, and — with a fake clock and fake app —
1-minute runs, one catch-up run after overlaps, run now, disabled tasks, missing tabs, opening and closing new tabs, one-time tasks and approval notifications.

## System tray & LLM settings control (1.9.8)

### System tray

Runs in the Windows notification area (system tray near the clock) while keeping open CLI tabs, scheduled tasks, Telegram remote, and the agent bridge active in the background.

Settings → **Startup · Tray**

- **On launch** (`StartInTray`): choose **Always start in system tray** (default), **Start in tray only at Windows startup** (`--startup`), or **Start as normal window**.
- **Close (×) button action** (`CloseToTray`): choose **Hide to system tray** (default) or **Exit app**. When hiding to tray on close is enabled, use **Exit** in the tray right-click menu (or Windows sign-out/shutdown) to quit completely.
- Launching the shortcut again while already running wakes and brings the existing instance to the front instead of opening a duplicate instance.
- **Tray icon actions**: click or double-click to open the window; right-click for **Open window / Bring window to front**, **Hide to tray**, **＋ New chat…**, **↻ Resume conversation…**, **Open tabs** switcher, **Browser shortcuts**, **⚙ Open settings**, quick toggles (**Show pet**, **Telegram remote**, **Hide to tray on close (×)**, **Launch at Windows startup**), and **Exit**.

### Inspecting, modifying, and saving Settings from each LLM

All three CLIs running inside an app tab (**Claude Code**, **Codex**, and **Antigravity (`agy`)**) can inspect, validate, modify, and save `[⚙ Settings]` through `AGENTCLIHUB_BROWSER_CLI settings` (alias `config`). Updates persist immediately to `settings.json`, Windows startup registration, the tray icon, and any open `[⚙ Settings]` view, while masking raw passwords, Telegram bot tokens, and OAuth tokens.

```powershell
& $env:AGENTCLIHUB_BROWSER_CLI settings get
& $env:AGENTCLIHUB_BROWSER_CLI settings set StartInTray startup
& $env:AGENTCLIHUB_BROWSER_CLI settings set CloseToTray true
& $env:AGENTCLIHUB_BROWSER_CLI settings patch '{"CodexModel":"gpt-5.4","CodexEffort":"high"}'
& $env:AGENTCLIHUB_BROWSER_CLI settings bookmark list
& $env:AGENTCLIHUB_BROWSER_CLI settings schedule list
```
