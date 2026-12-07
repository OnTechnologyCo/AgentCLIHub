"""Browser regression checks: python -m unittest discover -s tests -v.

Requires Python Playwright and Microsoft Edge. Uses the shipped HTML/xterm bundle
with a fake WebView2 message bridge; no CLI, account or model API is contacted.
"""
from pathlib import Path
import unittest

from playwright.sync_api import sync_playwright


class TerminalWakeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.playwright = sync_playwright().start()
        cls.browser = cls.playwright.chromium.launch(channel="msedge", headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.playwright.stop()

    def setUp(self):
        self.page = self.browser.new_page()
        self.errors = []
        self.page.on("pageerror", lambda error: self.errors.append(str(error)))
        self.page.clock.install()
        self.page.add_init_script("""
            window.sent = [];
            window.chrome = {webview: {
                postMessage: m => sent.push({...m, at: performance.now()}),
                addEventListener: (_, handler) => window.receive = handler
            }};
        """)
        self.page.goto((Path(__file__).resolve().parents[1] / "web/index.html").as_uri())

    def tearDown(self):
        self.page.close()
        self.assertEqual(self.errors, [])

    def message(self, **message):
        self.page.evaluate("m => receive({data: m})", message)

    def open_terminal(self, id="cx", backend="codex_cli", ready=True, login=False, focus=True):
        self.message(t="tab.opened", id=id, backend=backend, cli="Test CLI",
                     name=id, cwd="C:/test", login=login)
        if ready:
            self.message(t="term.ready", id=id)
        if focus:
            self.message(t="term.out", id=id, data="\x1b[?1004h")
        self.page.clock.run_for(100)

    def clear_messages(self):
        self.page.evaluate("sent.length = 0")

    def test_restored_tabs_start_their_own_session_in_the_same_workspace(self):
        for tab, backend, account, session in (
            ("cc1", "claude_code", "account-a", "claude-first"),
            ("cc2", "claude_code", "account-b", "claude-second"),
            ("cx1", "codex_cli", "", "codex-first"),
            ("cx2", "codex_cli", "", "codex-second"),
            ("ag1", "antigravity_cli", "account-c", "antigravity-first"),
        ):
            self.message(t="tab.opened", id=tab, backend=backend, cli="Test CLI", name=tab,
                         cwd="C:/same-workspace", account=account, fresh=False, sessionId=session)
            self.page.clock.run_for(300)
            starts = self.page.evaluate("id => sent.filter(m => m.t === 'term.start' && m.id === id)", tab)
            self.assertEqual(len(starts), 1)
            self.assertEqual(starts[0]["sessionId"], session)
            self.assertFalse(starts[0]["fresh"])

    def inputs(self):
        return self.page.evaluate("sent.filter(m => m.t === 'term.in')")

    def assert_quiet(self):
        self.clear_messages()
        self.page.clock.run_for(1600)
        self.assertEqual(self.inputs(), [])

    def test_idle_codex_wakes_without_typing_or_changing_draft(self):
        self.open_terminal()
        self.page.locator("#input").fill("작성 중인 초안")
        self.page.clock.run_for(100)
        self.clear_messages()
        self.page.clock.run_for(2100)
        signals = self.inputs()
        self.assertGreaterEqual(len(signals), 3)
        self.assertTrue(all(m["id"] == "cx" and m["data"] == "\x1b[I" for m in signals))
        self.assertTrue(all(b["at"] - a["at"] >= 500 for a, b in zip(signals, signals[1:])))
        self.assertEqual(self.page.locator("#input").input_value(), "작성 중인 초안")
        self.assertTrue(self.page.locator("#input").evaluate("e => e === document.activeElement"))
        self.assertFalse(self.page.evaluate("sent.some(m => m.t === 'term.send')"))

    def test_normal_output_suppresses_wakes_then_idle_recovers(self):
        self.open_terminal()
        self.clear_messages()
        for i in range(15):
            self.message(t="term.out", id="cx", data=f"\rWorking {i}s")
            self.page.clock.run_for(100)
        self.assertEqual(self.inputs(), [])
        self.assertIn("Working 14s", self.page.locator(".pane.on .xterm-rows").inner_text())
        self.page.clock.run_for(1100)
        self.assertGreaterEqual(len(self.inputs()), 1)

    def test_only_active_codex_is_woken(self):
        self.open_terminal("cx")
        self.open_terminal("cx2")
        self.clear_messages()
        self.page.clock.run_for(1600)
        self.assertTrue(self.inputs())
        self.assertTrue(all(m["id"] == "cx2" for m in self.inputs()))
        self.open_terminal("cc", backend="claude_code")
        self.assert_quiet()

    def test_starting_login_and_unrequested_focus_are_excluded(self):
        for options in ({"ready": False}, {"login": True}, {"focus": False}):
            with self.subTest(options=options):
                self.open_terminal(**options)
                self.assert_quiet()
                self.message(t="tab.closed", id="cx")
                self.page.clock.run_for(100)

    def test_focus_reporting_can_be_disabled_by_cli(self):
        self.open_terminal()
        self.message(t="term.out", id="cx", data="\x1b[?1004l")
        self.page.clock.run_for(100)
        self.assert_quiet()

    def test_hidden_and_unfocused_documents_are_excluded(self):
        self.open_terminal()
        self.page.evaluate("Object.defineProperty(document, 'hidden', {configurable: true, value: true})")
        self.assert_quiet()
        self.page.evaluate("delete document.hidden; document.hasFocus = () => false")
        self.assert_quiet()

    def test_settings_browser_and_dialogs_are_excluded(self):
        self.open_terminal()
        self.page.locator("#tab-conf").click()
        self.assert_quiet()
        self.page.evaluate("showTab('cx')")
        self.page.clock.run_for(100)
        for selector in ("#hist", "#pick", "#swap"):
            with self.subTest(dialog=selector):
                self.page.locator(selector).evaluate("e => e.classList.add('on')")
                self.assert_quiet()
                self.page.locator(selector).evaluate("e => e.classList.remove('on')")
        self.message(t="tab.opened", id="web", kind="browser", name="Browser", url="about:blank")
        self.page.clock.run_for(100)
        self.assert_quiet()

    def test_agent_browser_close_removes_tab_and_keeps_user_browser_and_draft(self):
        self.open_terminal()
        self.page.locator("#input").fill("보존할 초안")
        self.message(t="tab.opened", id="user-web", kind="browser", name="User tab", url="https://example.test/user")
        self.message(t="tab.opened", id="agent-web", kind="browser", name="Agent tab", url="https://example.test/task")
        self.message(t="tab.closed", id="agent-web")
        self.page.clock.run_for(100)
        self.assertEqual(self.page.locator(".tab[data-id='agent-web']").count(), 0)
        self.assertEqual(self.page.evaluate("[...TABS.keys()]"), ["cx", "user-web"])
        self.assertEqual(self.page.evaluate("active"), "user-web")
        self.assertEqual(self.page.locator("#input").input_value(), "보존할 초안")
        self.assertEqual(self.page.evaluate("sent.filter(m => m.t === 'browser.layout').at(-1).id"), "user-web")

    def test_agent_background_browser_close_preserves_active_cli(self):
        self.open_terminal()
        self.message(t="tab.opened", id="agent-web", kind="browser", name="Agent tab", url="https://example.test/task")
        self.page.evaluate("showTab('cx')")
        self.page.locator("#input").fill("계속 작성")
        self.clear_messages()
        self.message(t="tab.closed", id="agent-web")
        self.page.clock.run_for(100)
        self.assertEqual(self.page.evaluate("active"), "cx")
        self.assertEqual(self.page.locator(".bview").count(), 0)
        self.assertEqual(self.page.locator("#input").input_value(), "계속 작성")
        self.assertFalse(self.page.evaluate("sent.some(m => m.t === 'term.start' || m.t === 'term.restart')"))
        self.assertEqual(self.page.evaluate("sent.filter(m => m.t === 'browser.layout').at(-1).id"), "")

    def test_last_browser_close_and_duplicate_notification_leave_no_ghost_tab(self):
        self.message(t="tab.opened", id="agent-web", kind="browser", name="Agent tab", url="https://example.test/task")
        self.message(t="tab.closed", id="agent-web")
        self.page.clock.run_for(100)
        self.assertEqual(self.page.evaluate("TABS.size"), 0)
        self.assertIsNone(self.page.evaluate("active"))
        self.assertEqual(self.page.locator(".bview").count(), 0)
        self.assertTrue(self.page.locator("#empty").is_visible())
        self.clear_messages()
        self.message(t="tab.closed", id="agent-web")
        self.assertFalse(self.page.evaluate("sent.some(m => m.t === 'tab.close')"))

    def test_exit_error_close_and_account_switch_stop_old_wakes(self):
        for event in ("term.exit", "term.error", "tab.switched", "tab.closed"):
            with self.subTest(event=event):
                self.open_terminal()
                self.message(t=event, id="cx", cli="Test CLI", backend="codex_cli")
                self.page.clock.run_for(100)
                self.assert_quiet()
                self.message(t="tab.closed", id="cx")

    def test_log_panel_does_not_resize_or_restart_terminal(self):
        self.open_terminal()
        self.message(t="term.out", id="cx", data="Conversation stays here\r\n")
        self.page.clock.run_for(400)
        before = self.page.evaluate("({cols:tab('cx').term.cols, rows:tab('cx').term.rows, height:tab('cx').pane.clientHeight})")
        self.clear_messages()
        for _ in range(4):
            self.page.locator("details.diag summary").click()
            self.page.clock.run_for(400)
        after = self.page.evaluate("({cols:tab('cx').term.cols, rows:tab('cx').term.rows, height:tab('cx').pane.clientHeight})")
        self.assertEqual(before, after)
        self.assertEqual(self.page.evaluate("sent.filter(m => ['term.resize','term.start','term.send'].includes(m.t))"), [])
        self.assertIn("Conversation stays here", self.page.locator(".pane.on .xterm-rows").inner_text())

    def test_multiline_input_and_attachments_do_not_resize_terminal(self):
        self.open_terminal("ag", backend="antigravity_cli", focus=False)
        self.message(t="term.out", id="ag", data="Long Antigravity conversation\r\n")
        self.page.clock.run_for(400)
        before = self.page.evaluate(
            "({cols:tab('ag').term.cols, rows:tab('ag').term.rows, "
            "pane:tab('ag').pane.clientHeight, foot:$('foot').offsetHeight})"
        )
        base_input_h = self.page.locator("#input").evaluate("e => e.offsetHeight")
        self.assertFalse(self.page.locator("#composer").evaluate("e => e.classList.contains('up')"))
        self.clear_messages()

        box = self.page.locator("#input")
        box.click()
        box.type("첫 줄")
        for n in range(2, 7):
            box.press("Shift+Enter")
            box.type(f"{n}번째 줄")
            self.page.clock.run_for(300)

        grown_h = box.evaluate("e => e.offsetHeight")
        self.assertGreater(grown_h, base_input_h)
        self.assertTrue(self.page.locator("#composer").evaluate("e => e.classList.contains('up')"))
        self.assertEqual(self.page.evaluate("sent.filter(m => m.t === 'term.resize')"), [])

        self.message(t="attach.picked", files=[{"path": "C:/test/a.txt", "name": "a.txt", "size": 1024}])
        self.message(t="attach.captured", dataUrl="data:image/png;base64,iVBORw0KGgo=", size=512)
        self.page.clock.run_for(400)
        self.assertEqual(self.page.locator("#atts .att").count(), 2)
        self.assertEqual(self.page.evaluate("sent.filter(m => m.t === 'term.resize')"), [])

        # Switching to a browser tab and back while multiline draft is present must not resize the CLI pane.
        self.message(t="tab.opened", id="web", kind="browser", name="Browser", url="about:blank")
        self.page.clock.run_for(300)
        self.assertFalse(self.page.locator("#inwrap").is_visible())
        self.page.evaluate("showTab('ag')")
        self.page.clock.run_for(400)
        self.assertEqual(self.page.evaluate("sent.filter(m => m.t === 'term.resize')"), [])

        # Submitting collapses input + attachments back to 1 line without resizing the terminal.
        box.click()
        box.press("Enter")
        self.page.clock.run_for(400)
        after = self.page.evaluate(
            "({cols:tab('ag').term.cols, rows:tab('ag').term.rows, "
            "pane:tab('ag').pane.clientHeight, foot:$('foot').offsetHeight})"
        )
        self.assertEqual(before, after)
        self.assertEqual(box.evaluate("e => e.offsetHeight"), base_input_h)
        self.assertFalse(self.page.locator("#composer").evaluate("e => e.classList.contains('up')"))
        self.assertEqual(self.page.evaluate("sent.filter(m => m.t === 'term.resize')"), [])
        sends = self.page.evaluate("sent.filter(m => m.t === 'term.send')")
        self.assertEqual(len(sends), 1)
        self.assertEqual(sends[0]["id"], "ag")
        self.assertIn("첫 줄\n2번째 줄", sends[0]["text"])
        self.assertEqual(len(sends[0]["attachments"]), 2)
        self.assertIn("Long Antigravity conversation", self.page.locator(".pane.on .xterm-rows").inner_text())

    def test_window_resize_sends_only_settled_dimensions(self):
        self.open_terminal()
        self.page.clock.run_for(400)
        self.clear_messages()
        for width in (1200, 1100, 1000):
            self.page.set_viewport_size({"width": width, "height": 800})
            self.page.clock.run_for(60)
        self.page.clock.run_for(400)
        resizes = self.page.evaluate("sent.filter(m => m.t === 'term.resize')")
        self.assertEqual(len(resizes), 1)
        actual = self.page.evaluate("({cols:tab('cx').term.cols, rows:tab('cx').term.rows})")
        self.assertEqual({k: resizes[0][k] for k in actual}, actual)
        self.assertEqual(resizes[0]["id"], "cx")

    def test_log_overlay_hides_native_browser_until_closed(self):
        self.message(t="tab.opened", id="web", kind="browser", name="Browser", url="about:blank")
        self.page.clock.run_for(400)
        self.clear_messages()
        self.page.locator("details.diag summary").click()
        self.page.clock.run_for(100)
        self.page.wait_for_function("sent.some(m => m.t === 'browser.layout')")
        self.assertEqual(self.page.evaluate("sent.filter(m => m.t === 'browser.layout').at(-1).id"), "")
        self.clear_messages()
        self.page.locator("details.diag summary").click()
        self.page.clock.run_for(100)
        self.page.wait_for_function("sent.some(m => m.t === 'browser.layout')")
        self.assertEqual(self.page.evaluate("sent.filter(m => m.t === 'browser.layout').at(-1).id"), "web")

    def antigravity_config(self, model="", language="ko"):
        self.message(t="conf", file="test-settings.json", version="1.6.0", settings={
            "AntigravityCliPath": "", "CodexCliPath": "keep-codex", "ClaudeCliPath": "keep-claude",
            "AntigravityModel": model, "AntigravityEffort": "", "AntigravityPermission": "", "Bookmarks": [], "UiLanguage": language},
            catalog={"antigravity_cli": {
                "display": "Antigravity", "memoryFile": "AGENTS.md / GEMINI.md", "models": [],
                "modelsComplete": False, "modelKey": "AntigravityModel", "effortKey": "AntigravityEffort",
                "pathKey": "AntigravityCliPath", "efforts": ["low", "medium", "high", "max"],
                "supportsAccounts": True, "supportsTransfer": True,
                "perm": [{"key": "AntigravityPermission", "label": "권한", "choices": ["sandbox", "dangerously-skip-permissions"]}]}},
            accounts=[{"backend": "antigravity_cli", "id": "", "name": "기본", "loggedIn": False}],
            detect={"antigravity_cli": {"found": True, "path": "C:/agy/agy.exe", "source": "PATH"}})

    def test_language_changes_immediately_without_restarting_cli_or_losing_drafts(self):
        self.open_terminal()
        self.message(t="term.out", id="cx", data="이 대화 내용은 그대로 유지\r\n")
        self.page.locator("#input").fill("작성 중인 한글 요청")
        self.page.locator("#tab-conf").click()
        self.antigravity_config("custom-model")
        self.page.locator("#ag-model-custom").fill("unsaved-model")
        self.page.clock.run_for(400)
        self.clear_messages()
        self.page.locator("#ui-language").select_option("en")
        self.assertEqual(self.page.locator("html").get_attribute("lang"), "en")
        self.assertEqual(self.page.locator("#newchat").inner_text(), "＋ New chat")
        self.assertEqual(self.page.locator("#tab-conf").inner_text(), "⚙ Settings")
        self.assertEqual(self.page.locator("#ag-model-custom").input_value(), "unsaved-model")
        self.assertEqual(self.page.locator("#input").input_value(), "작성 중인 한글 요청")
        self.assertIn("Permissions", self.page.locator("#conf").inner_text())
        self.assertIn("No shortcuts", self.page.locator("#conf").inner_text())
        self.assertEqual(self.page.evaluate("sent.filter(m => m.t === 'conf.language').at(-1).language"), "en")
        self.assertEqual(self.page.evaluate("sent.filter(m => ['term.start','term.in','term.send'].includes(m.t))"), [])
        self.assertEqual(self.page.locator("#conf-save").inner_text(), "Save")
        self.page.locator("#conf-save").click()
        saved = self.page.evaluate("sent.filter(m => m.t === 'conf.save').at(-1).v")
        self.assertEqual(saved["UiLanguage"], "en")
        self.assertEqual(saved["AntigravityModel"], "unsaved-model")
        self.page.locator("#ui-language").select_option("ko")
        self.assertEqual(self.page.locator("#newchat").inner_text(), "＋ 새 대화")
        self.page.evaluate("showTab('cx')")
        self.page.clock.run_for(100)
        self.assertIn("이 대화 내용은 그대로 유지", self.page.locator(".pane.on .xterm-rows").inner_text())

    def test_default_account_can_be_renamed_without_login_or_delete_controls(self):
        self.page.locator("#tab-conf").click()
        self.antigravity_config()
        row = self.page.locator('.an[data-backend="antigravity_cli"][data-account-id=""]')
        ops = row.locator("xpath=following-sibling::div[2]")
        self.assertEqual(ops.get_by_role("button").all_text_contents(), ["이름"])
        ops.get_by_role("button", name="이름", exact=True).click()
        row.locator("input").fill("회사 Google")
        row.locator("input").press("Enter")
        rename = self.page.evaluate("sent.filter(m => m.t === 'account.rename').at(-1)")
        self.assertEqual({k: rename[k] for k in ("id", "backend", "name")},
                         {"id": "", "backend": "antigravity_cli", "name": "회사 Google"})
        self.page.locator('[data-conf-draft="new-account:antigravity_cli"]').fill("개인 Google")
        self.page.get_by_role("button", name="＋ Antigravity 계정 추가", exact=True).click()
        self.assertTrue(self.page.evaluate("sent.some(m => m.t === 'account.add' && m.backend === 'antigravity_cli' && m.name === '개인 Google')"))

    def test_custom_default_name_is_preserved_in_picker_transfer_and_tab(self):
        self.message(t="newchat", last="codex_cli", items=[{
            "backend": "codex_cli", "display": "Codex", "found": True, "usable": True,
            "account": "", "accountName": "회사 GPT", "opts": []}])
        self.assertIn("회사 GPT", self.page.locator("#plist").inner_text())
        self.page.locator("#plist button.prow").click()
        self.open_terminal()
        self.message(t="tab.account", id="cx", account="", accountName="회사 GPT")
        self.assertIn("회사 GPT", self.page.locator("#tabs").inner_text())
        self.message(t="switch", id="cx", loading=False,
                     **{"from": {"display": "Codex", "account": "", "accountName": "회사 GPT"}},
                     session={"title": "fixture", "turns": 1},
                     items=[{"backend": "antigravity_cli", "display": "Antigravity", "account": "", "accountName": "회사 Google", "usable": True, "how": "context"}])
        self.assertIn("회사 GPT", self.page.locator("#sfrom").inner_text())
        self.assertIn("회사 Google", self.page.locator("#slist").inner_text())

    def test_language_restores_from_settings_and_cached_first_paint(self):
        self.antigravity_config(language="en")
        self.assertEqual(self.page.locator("#resume").inner_text(), "↻ Resume")
        self.page.reload()
        self.assertEqual(self.page.locator("#newchat").inner_text(), "＋ New chat")
        self.antigravity_config(language="ko")
        self.assertEqual(self.page.locator("#newchat").inner_text(), "＋ 새 대화")
        self.antigravity_config(language="invalid")
        self.assertEqual(self.page.locator("html").get_attribute("lang"), "ko")

    def test_english_context_menu_transfer_and_host_errors_preserve_user_text(self):
        self.antigravity_config(language="en")
        self.open_terminal("ag", backend="antigravity_cli")
        self.message(t="tab.renamed", id="ag", alias="설정")
        self.assertIn("설정", self.page.locator("#tabs").inner_text())
        self.page.locator("#tabs .tab").click(button="right")
        self.page.locator("#menu button").filter(has_text="Continue with another CLI/account").click()
        self.message(t="switch", id="ag", loading=False,
                     **{"from": {"display": "Antigravity", "account": "", "accountName": "기본"}},
                     session={"title": "로그인", "turns": 2, "when": "10-01 12:00", "id": "s"},
                     items=[{"backend": "codex_cli", "display": "Codex", "account": "", "accountName": "기본", "usable": True, "how": "copy"}])
        self.assertIn("Default", self.page.locator("#sfrom").inner_text())
        self.assertIn("로그인", self.page.locator("#ssess").inner_text())
        self.assertIn("2 user messages", self.page.locator("#ssess").inner_text())
        self.message(t="switch.session", id="ag", session={"error": "Antigravity 텍스트 기록이 아직 없습니다. 응답이 끝난 뒤 다시 시도해 주세요."})
        self.assertIn("not available yet", self.page.locator("#ssess").inner_text())
        self.assertTrue(self.page.locator("#slist button.prow").is_disabled())

    def test_english_settings_have_no_untranslated_app_labels(self):
        self.page.locator("#tab-conf").click()
        self.antigravity_config(language="en")
        text = self.page.locator("#conf").inner_text().replace("한국어", "")
        import re
        self.assertIsNone(re.search(r"[가-힣]", text), text)
        self.message(t="conf.models.loading", request=1, path="")
        self.message(t="conf.models", request=1, error="모델 목록을 읽지 못했습니다(종료 코드 7). CLI 로그인과 네트워크를 확인해 주세요.")
        self.assertIn("exit code 7", self.page.locator("#ag-model-status").inner_text())

    def test_antigravity_picker_and_terminal_use_own_identity(self):
        self.message(t="newchat", last="antigravity_cli", items=[{
            "backend": "antigravity_cli", "display": "Antigravity", "found": True, "usable": True,
            "account": "", "accountName": "기본", "opts": []}])
        self.page.clock.run_for(100)
        row = self.page.locator("#plist button[data-backend='antigravity_cli']")
        self.assertEqual(row.locator(".cli").inner_text(), "AG")
        row.click()
        self.assertTrue(self.page.evaluate("sent.some(m => m.t === 'tab.new' && m.backend === 'antigravity_cli')"))
        self.open_terminal("ag", backend="antigravity_cli")
        self.assertEqual(self.page.locator(".tab.on .cli").inner_text(), "AG")
        self.assertTrue(self.page.evaluate("tabMenu('ag').some(m => m && m.label === '다른 CLI·계정으로 이어가기…')"))
        self.assert_quiet()  # Codex FocusIn 호환 신호를 Antigravity 에 보내지 않는다.
        self.page.locator("#input").fill("한글 메시지")
        self.page.evaluate("send()")
        self.assertTrue(self.page.evaluate("sent.some(m => m.t === 'term.send' && m.id === 'ag' && m.text === '한글 메시지')"))

    def test_antigravity_settings_save_and_file_picker_are_isolated(self):
        self.page.locator("#tab-conf").click()
        self.antigravity_config()
        self.page.clock.run_for(100)
        card = self.page.locator("#conf .card").filter(has=self.page.locator(".h", has_text="Antigravity"))
        self.page.locator("#ag-model").select_option("__custom_model__")
        self.page.locator("#ag-model-custom").fill("Gemini test model")
        card.locator("select").nth(1).select_option("high")
        card.locator("select").nth(2).select_option("sandbox")
        self.assertIn("Antigravity 계정 추가", self.page.locator("#conf").inner_text())
        usage_text = self.page.locator("#usage").inner_text()
        self.assertIn("Gemini", usage_text)
        self.assertNotIn("Antigravity", usage_text)
        self.assertEqual(self.page.locator("#run-at-startup").input_value(), "false")
        self.page.locator("#run-at-startup").select_option("true")
        self.assertTrue(self.page.evaluate("sent.some(m => m.t === 'conf.startup' && m.on === true)"))
        self.message(t="conf.startup.state", on=False)
        self.assertEqual(self.page.locator("#run-at-startup").input_value(), "false")
        self.message(t="cli.picked", which="antigravity_cli", path="D:/CLI 한글/agy.exe")
        self.page.locator("#conf-save").click()
        saved = self.page.evaluate("sent.filter(m => m.t === 'conf.save').at(-1).v")
        self.assertEqual(saved["AntigravityCliPath"], "D:/CLI 한글/agy.exe")
        self.assertEqual(saved["AntigravityModel"], "Gemini test model")
        self.assertEqual(saved["AntigravityEffort"], "high")
        self.assertEqual(saved["AntigravityPermission"], "sandbox")
        self.assertEqual(saved["CodexCliPath"], "keep-codex")
        self.assertEqual(saved["ClaudeCliPath"], "keep-claude")

    def test_antigravity_model_dropdown_saves_id_and_preserves_drafts_on_refresh(self):
        self.page.locator("#tab-conf").click()
        self.antigravity_config()
        self.message(t="conf.models.loading", request=1, path="")
        self.assertTrue(self.page.locator("#ag-model-refresh").is_disabled())
        self.message(t="conf.models", request=1, models=["gemini-test", "claude-test"],
                     modelLabels={"gemini-test": "Gemini Test", "claude-test": "Claude Test"})
        select = self.page.get_by_role("combobox", name="Antigravity 모델", exact=True)
        select.select_option(label="Gemini Test")
        self.assertFalse(self.page.locator("#ag-model-custom").is_visible())
        card = self.page.locator("#conf .card").filter(has=self.page.locator(".h", has_text="Antigravity"))
        card.locator("select").nth(1).select_option("high")
        self.page.locator("#ag-model-refresh").click()
        self.assertTrue(self.page.evaluate("sent.some(m => m.t === 'conf.models.refresh' && m.path === '')"))
        self.message(t="conf.models.loading", request=2, path="")
        self.message(t="conf.models", request=2, models=["gemini-test", "new-test"],
                     modelLabels={"gemini-test": "Gemini Test", "new-test": "New Model"})
        self.assertEqual(select.input_value(), "gemini-test")
        self.assertIn("New Model", select.inner_text())
        self.page.locator("#conf-save").click()
        saved = self.page.evaluate("sent.filter(m => m.t === 'conf.save').at(-1).v")
        self.assertEqual(saved["AntigravityModel"], "gemini-test")
        self.assertEqual(saved["AntigravityEffort"], "high")
        self.assertEqual(saved["CodexCliPath"], "keep-codex")

    def test_antigravity_model_errors_and_stale_responses_preserve_custom_value(self):
        self.page.locator("#tab-conf").click()
        self.antigravity_config(model="saved-custom")
        self.assertEqual(self.page.locator("#ag-model-custom").input_value(), "saved-custom")
        self.message(t="conf.models.loading", request=1, path="")
        self.message(t="conf.models.loading", request=2, path="")
        self.message(t="conf.models", request=1, models=["stale"], modelLabels={"stale": "Old response"})
        self.assertNotIn("Old response", self.page.locator("#ag-model").inner_text())
        self.message(t="conf.models", request=2, error="로그인을 확인해 주세요.")
        self.assertIn("로그인", self.page.locator("#ag-model-status").inner_text())
        self.assertFalse(self.page.locator("#ag-model-refresh").is_disabled())
        self.page.locator("#conf-save").click()
        self.assertEqual(self.page.evaluate("sent.filter(m => m.t === 'conf.save').at(-1).v.AntigravityModel"), "saved-custom")

    def test_antigravity_transfer_is_available_in_tab_context_menu(self):
        self.open_terminal("ag", backend="antigravity_cli")
        self.page.locator(".tab[data-id='ag']").click(button="right")
        self.page.locator("#menu button").filter(has_text="다른 CLI·계정으로 이어가기…").click()
        self.assertTrue(self.page.evaluate("sent.some(m => m.t === 'switch.list' && m.id === 'ag')"))
        self.message(t="switch", id="ag", **{"from": {"backend": "antigravity_cli", "display": "Antigravity"}},
                     loading=True, items=[{"backend": "codex_cli", "display": "Codex", "account": "", "usable": True, "how": "copy"}])
        row = self.page.locator("#slist button[data-backend='codex_cli']")
        self.assertTrue(row.is_disabled())
        self.message(t="switch.session", id="ag", session={"id": "s1", "title": "옮길 요청", "turns": 2, "when": "10-01 21:00"})
        self.assertFalse(row.is_disabled())
        row.click()
        self.assertTrue(self.page.evaluate("sent.some(m => m.t === 'tab.switch' && m.id === 'ag' && m.backend === 'codex_cli')"))

    def test_transfer_to_antigravity_keeps_tab_and_explains_handoff(self):
        self.open_terminal("cx")
        self.message(t="switch", id="cx", **{"from": {"backend": "codex_cli", "display": "Codex"}}, loading=False,
                     session={"id": "s1", "title": "앞 대화", "turns": 2, "when": "10-01 21:00"},
                     items=[{"backend": "antigravity_cli", "display": "Antigravity", "account": "", "usable": True, "how": "context"}])
        row = self.page.locator("#slist button[data-backend='antigravity_cli']")
        self.assertIn("인계 파일", row.inner_text())
        self.assertEqual(row.locator(".cli").inner_text(), "AG")
        row.click()
        self.assertTrue(self.page.evaluate("sent.some(m => m.t === 'tab.switch' && m.id === 'cx' && m.backend === 'antigravity_cli')"))
        self.message(t="tab.switched", id="cx", backend="antigravity_cli", cli="Antigravity", account="", fresh=True)
        self.assertEqual(self.page.evaluate("TABS.size"), 1)
        self.assertEqual(self.page.locator(".tab.on .cli").inner_text(), "AG")
        self.assertTrue(self.page.evaluate("sent.some(m => m.t === 'term.start' && m.id === 'cx' && m.fresh)"))

    def test_unreadable_transfer_source_keeps_original_tab(self):
        self.open_terminal("ag", backend="antigravity_cli")
        self.message(t="switch", id="ag", **{"from": {"backend": "antigravity_cli", "display": "Antigravity"}},
                     loading=True, items=[{"backend": "codex_cli", "display": "Codex", "usable": True, "how": "copy"}])
        self.message(t="switch.session", id="ag", session={"error": "대화 본문을 아직 읽을 수 없습니다."})
        self.assertTrue(self.page.locator("#slist button").is_disabled())
        self.assertIn("읽을 수 없습니다", self.page.locator("#ssess").inner_text())
        self.assertEqual(self.page.evaluate("tab('ag').backend"), "antigravity_cli")
        self.assertFalse(self.page.evaluate("sent.some(m => m.t === 'tab.switch')"))

    def test_antigravity_history_resumes_with_its_backend(self):
        self.message(t="history", items=[{"backend": "antigravity_cli", "cli": "Antigravity",
            "id": "ag-session", "cwd": "C:/workspace", "folder": "workspace", "title": "이전 대화",
            "when": "2026-10-01 20:00", "account": ""}])
        self.page.locator("#hist").evaluate("e => e.classList.add('on')")
        self.assertIn("Antigravity", self.page.locator("#hlist").inner_text())
        self.page.locator("#hlist .hrow").click()
        self.assertTrue(self.page.evaluate("sent.some(m => m.t === 'tab.resume' && m.backend === 'antigravity_cli' && m.sessionId === 'ag-session')"))


    def schedule_state(self, **extra):
        job = {"Id": "job1", "Name": "빌드 점검", "Enabled": True, "Prompt": "빌드 상태를 알려 줘", "Target": "tab",
               "TabName": "project", "Folder": "", "Backend": "antigravity_cli", "Account": "", "Model": "", "Effort": "", "CloseTab": False,
               "Repeat": "interval", "Every": 1, "Unit": "m", "Time": "09:00", "Days": [1, 3], "At": "", "Cron": "",
               "Telegram": False, "next": 1789000000000, "running": False, "pending": False,
               "last": {"runId": "r1", "jobId": "job1", "jobName": "빌드 점검", "trigger": "auto", "started": 1788999900000,
                        "finished": 1788999960000, "status": "ok", "tab": "project", "answer": "빌드 정상", "error": ""}}
        job.update(extra)
        self.message(t="sched.state", state={"jobs": [job], "history": [job["last"]], "telegram": False, "note": ""})
        return job

    def test_schedule_card_lists_runs_and_saves_minute_task(self):
        self.page.locator("#tab-conf").click()
        self.antigravity_config()
        self.schedule_state()
        row = self.page.locator("#sched-list .sjob[data-sched-id='job1']")
        self.assertIn("빌드 점검", row.inner_text())
        self.assertIn("1분마다", row.inner_text())
        self.assertIn("탭: project", row.inner_text())
        self.assertIn("최근 성공", row.inner_text())
        row.get_by_role("button", name="지금 실행", exact=True).click()
        self.assertTrue(self.page.evaluate("sent.some(m => m.t === 'sched.run' && m.id === 'job1')"))
        row.locator("select").select_option("false")
        self.assertTrue(self.page.evaluate("sent.some(m => m.t === 'sched.enable' && m.id === 'job1' && m.on === false)"))
        hist = self.page.locator("#sched-hist .shrow").first
        hist.click()
        self.assertIn("빌드 정상", hist.locator("pre").inner_text())

        self.page.locator("#sched-add").click()
        self.assertTrue(self.page.locator("#sched-add").is_disabled())
        self.page.locator("#sched-prompt").fill("테스트 결과를 요약해 줘")
        self.page.locator("#sched-target").select_option("tab")
        self.page.locator("#sched-tab").fill("project")
        self.page.locator("#sched-repeat").select_option("interval")
        self.page.locator("#sched-every").fill("1")
        self.page.locator("#sched-telegram").select_option("true")
        self.page.clock.run_for(400)
        self.assertTrue(self.page.evaluate("sent.some(m => m.t === 'sched.preview' && m.job.Every === 1)"))
        seq = self.page.evaluate("sent.filter(m => m.t === 'sched.preview').at(-1).seq")
        self.message(t="sched.preview", seq=seq, times=[1789000060000, 1789000120000], error=None)
        self.assertNotEqual(self.page.locator("#sched-preview").inner_text(), "")
        self.page.locator("#sched-save").click()
        saved = self.page.evaluate("sent.filter(m => m.t === 'sched.save').at(-1).job")
        self.assertEqual((saved["Target"], saved["TabName"], saved["Repeat"], saved["Every"], saved["Unit"], saved["Telegram"]),
                         ("tab", "project", "interval", 1, "m", True))
        self.assertEqual(saved["Prompt"], "테스트 결과를 요약해 줘")
        self.message(t="sched.saved", ok=False, error="간격은 1분 이상이어야 합니다.")
        self.assertIn("1분 이상", self.page.locator("#sched-err").inner_text())
        self.message(t="sched.saved", ok=True, id="job2")
        self.assertEqual(self.page.locator("#sched-form").inner_text(), "")

    def test_schedule_new_tab_form_and_weekly_cron_inputs(self):
        self.page.locator("#tab-conf").click()
        self.antigravity_config()
        self.schedule_state()
        self.page.locator("#sched-list .sjob").get_by_role("button", name="편집", exact=True).click()
        self.assertEqual(self.page.locator("#sched-prompt").input_value(), "빌드 상태를 알려 줘")
        self.page.locator("#sched-target").select_option("new")
        self.page.locator("#sched-folder").fill("D:/작업 폴더")
        self.page.locator("#sched-model").select_option("__custom_model__")
        self.page.locator("#sched-model-custom").fill("gemini-2.5-flash")
        self.page.locator("#sched-effort").select_option("low")
        self.page.locator("#sched-close").select_option("close")
        self.page.locator("#sched-repeat").select_option("weekly")
        self.page.locator("#sched-days input[data-day='5']").check()
        self.page.locator("#sched-time").fill("18:30")
        # 다른 상태가 와도 편집 중인 값은 그대로다.
        self.schedule_state(running=True, pending=True, Target="new", Folder="D:/작업 폴더", Model="gemini-2.5-flash", Effort="low", TabMode="reuse")
        self.assertIn("끝나면 한 번 더 실행", self.page.locator("#sched-list").inner_text())
        self.assertIn("gemini-2.5-flash · low", self.page.locator("#sched-list").inner_text())
        self.assertIn("같은 탭 이어서", self.page.locator("#sched-list").inner_text())
        self.assertEqual(self.page.locator("#sched-folder").input_value(), "D:/작업 폴더")
        self.assertEqual(self.page.locator("#sched-model-custom").input_value(), "gemini-2.5-flash")
        self.page.locator("#sched-save").click()
        saved = self.page.evaluate("sent.filter(m => m.t === 'sched.save').at(-1).job")
        self.assertEqual((saved["Id"], saved["Target"], saved["Folder"], saved["Model"], saved["Effort"], saved["TabMode"], saved["CloseTab"], saved["Repeat"], saved["Days"], saved["Time"]),
                         ("job1", "new", "D:/작업 폴더", "gemini-2.5-flash", "low", "close", True, "weekly", [1, 3, 5], "18:30"))
        self.page.locator("#sched-close").select_option("reuse")
        self.page.locator("#sched-repeat").select_option("cron")
        self.page.locator("#sched-cron").fill("*/5 9-18 * * 1-5")
        self.page.locator("#sched-save").click()
        saved_reuse = self.page.evaluate("sent.filter(m => m.t === 'sched.save').at(-1).job")
        self.assertEqual((saved_reuse["TabMode"], saved_reuse["CloseTab"], saved_reuse["Cron"]), ("reuse", False, "*/5 9-18 * * 1-5"))
        self.page.locator("#sched-folder").fill("")
        self.page.get_by_role("button", name="찾아보기", exact=True).last.click()
        self.assertTrue(self.page.evaluate("sent.some(m => m.t === 'sched.pick')"))
        self.message(t="sched.picked", path="C:/picked")
        self.assertEqual(self.page.locator("#sched-folder").input_value(), "C:/picked")

    def test_background_schedule_tab_does_not_steal_focus(self):
        self.open_terminal()
        self.page.locator("#input").fill("작성 중")
        self.message(t="tab.opened", id="t9", kind="cli", cwd="C:/w", name="w", backend="claude_code", cli="Claude Code",
                     alias="⏰ 점검", account="", background=True)
        self.page.clock.run_for(100)
        self.assertEqual(self.page.evaluate("active"), "cx")
        self.assertTrue(self.page.evaluate("TABS.has('t9')"))
        self.assertTrue(self.page.evaluate("sent.some(m => m.t === 'term.start' && m.id === 't9')"))
        self.assertEqual(self.page.locator("#input").input_value(), "작성 중")

    def test_schedule_model_and_effort_adapt_to_selected_cli(self):
        self.page.locator("#tab-conf").click()
        self.message(
            t="conf", file="C:/test/settings.json", version="1.9.7",
            settings={"UiLanguage": "ko", "Bookmarks": [], "CodexModel": "gpt-5.6", "CodexEffort": "ultra"},
            catalog={
                "claude_code": {"display": "Claude Code", "memoryFile": "CLAUDE.md", "models": ["opus", "sonnet", "haiku"],
                                "modelsComplete": False, "efforts": ["low", "medium", "high", "max"],
                                "modelKey": "ClaudeModel", "effortKey": "ClaudeEffort", "pathKey": "ClaudeCliPath", "perm": []},
                "codex_cli": {"display": "Codex", "memoryFile": "AGENTS.md", "models": ["gpt-5.5", "gpt-5.6"],
                              "modelsComplete": True, "efforts": ["low", "medium", "high", "xhigh", "ultra"],
                              "effortsByModel": {"gpt-5.5": ["low", "medium", "high", "xhigh"], "gpt-5.6": ["low", "medium", "high", "xhigh", "ultra"]},
                              "modelKey": "CodexModel", "effortKey": "CodexEffort", "pathKey": "CodexCliPath", "perm": []},
            },
            accounts=[{"backend": "claude_code", "id": "", "name": "기본", "loggedIn": True},
                      {"backend": "codex_cli", "id": "", "name": "기본", "loggedIn": True}],
            detect={"claude_code": {"found": True, "path": "claude", "source": "PATH"},
                    "codex_cli": {"found": True, "path": "codex", "source": "PATH"}})
        self.schedule_state()
        self.page.locator("#sched-add").click()
        self.page.locator("#sched-model").fill("haiku")
        self.page.locator("#sched-effort").select_option("low")
        # CLI 를 바꾸면 이전 CLI 의 모델·추론 강도가 섞이지 않게 비우고 새 CLI 의 목록을 보여 준다.
        self.page.locator("#sched-backend").select_option("codex_cli")
        self.assertEqual(self.page.locator("#sched-model").input_value(), "")
        self.assertEqual(self.page.locator("#sched-effort").input_value(), "")
        # 모델이 (설정 기본값) 이면 전역 CodexModel(gpt-5.6) 기준으로 ultra 가 열리고, gpt-5.5 로 바꾸면 빠진다.
        self.assertIn("ultra", self.page.locator("#sched-effort option").all_text_contents())
        self.page.locator("#sched-effort").select_option("ultra")
        self.page.locator("#sched-model").select_option("gpt-5.5")
        self.assertNotIn("ultra", self.page.locator("#sched-effort option").all_text_contents())
        self.assertEqual(self.page.locator("#sched-effort").input_value(), "")

    def test_english_schedule_card_has_no_untranslated_labels(self):
        self.page.locator("#tab-conf").click()
        self.antigravity_config(language="en")
        self.schedule_state(Name="Nightly", Prompt="check", TabName="proj", Repeat="weekly",
                            last={"runId": "r1", "jobId": "job1", "jobName": "Nightly", "trigger": "manual", "started": 1788999900000,
                                  "finished": 1788999960000, "status": "failed", "tab": "proj", "answer": "", "error": "Tab 'proj' was not found."})
        import re
        self.page.locator("#sched-add").click()
        for repeat in ("interval", "daily", "weekly", "once", "cron"):
            self.page.locator("#sched-repeat").select_option(repeat)
            for target in ("new", "tab"):
                self.page.locator("#sched-target").select_option(target)
                if target == "new":
                    self.page.locator("#sched-model").select_option("__custom_model__")
                text = self.page.locator("#conf").inner_text().replace("한국어", "")
                self.assertIsNone(re.search(r"[가-힣]", text), f"{repeat}/{target}: {text}")
        self.assertIn("Weekly Mon, Wed", self.page.locator("#sched-list").inner_text())
        self.assertIn("Last failure", self.page.locator("#sched-list").inner_text())

    def history_fixture(self):
        self.page.locator("#resume").click()
        self.message(t="history", items=[
            {"backend": "claude_code", "cli": "Claude Code", "id": "first", "cwd": "C:/first",
             "folder": "first", "title": "First", "when": "2026-10-19", "account": "account-a"},
            {"backend": "claude_code", "cli": "Claude Code", "id": "second", "cwd": "C:/second",
             "folder": "second", "title": "Second", "when": "2026-10-19", "account": "account-b"}])

    def history_choices(self):
        self.message(t="switch", id="history-test", history=True, loading=True,
                     **{"from": {"backend": "claude_code", "display": "Claude Code", "account": "account-b"}},
                     items=[{"backend": "claude_code", "display": "Claude Code", "account": "account-a",
                             "accountName": "A", "usable": True, "how": "same"}])

    def test_filtered_history_right_click_keeps_exact_source(self):
        self.history_fixture()
        self.page.locator("#hq").fill("Second")
        self.clear_messages()
        self.page.locator("#hlist .hrow .ti").click(button="right")
        self.page.locator("#menu button").first.click()
        request = self.page.evaluate("sent.find(m => m.t === 'history.switch.list')")
        self.assertEqual((request["sessionId"], request["account"], request["cwd"]),
                         ("second", "account-b", "C:/second"))
        self.assertFalse(self.page.evaluate("sent.some(m => m.t === 'tab.resume')"))

    def test_history_account_transfer_needs_no_source_terminal(self):
        self.history_fixture()
        self.history_choices()
        self.assertTrue(self.page.locator("#slist button").is_disabled())
        self.message(t="switch.session", id="history-test", session={"id": "second", "title": "Second", "turns": 2})
        self.page.locator("#slist button").click()
        self.assertTrue(self.page.locator("#slist button").is_disabled())
        request = self.page.evaluate("sent.find(m => m.t === 'history.switch')")
        self.assertEqual((request["backend"], request["account"]), ("claude_code", "account-a"))
        self.message(t="history.switched", id="history-test")
        self.assertFalse(self.page.locator("#swap").is_visible())
        self.assertFalse(self.page.locator("#hist").is_visible())
        self.assertFalse(self.page.evaluate("sent.some(m => m.t === 'tab.switch')"))

    def test_history_transfer_failure_preserves_list_and_existing_tab(self):
        self.open_terminal("existing")
        self.page.locator("#input").fill("draft")
        self.history_fixture()
        self.history_choices()
        self.message(t="switch.session", id="history-test", session={"id": "second", "title": "Second", "turns": 2})
        self.page.locator("#slist button").click()
        self.message(t="history.switch.failed", id="history-test", error="Source file unavailable")
        self.assertIn("Source file unavailable", self.page.locator("#ssess").inner_text())
        self.assertTrue(self.page.locator("#hist").is_visible())
        self.assertFalse(self.page.locator("#slist button").is_disabled())
        self.assertEqual(self.page.locator("#input").input_value(), "draft")
        self.assertTrue(self.page.evaluate("TABS.has('existing')"))

    def test_history_left_click_still_resumes_original_account(self):
        self.history_fixture()
        self.clear_messages()
        self.page.locator("#hlist .hrow").nth(1).click()
        request = self.page.evaluate("sent.find(m => m.t === 'tab.resume')")
        self.assertEqual((request["sessionId"], request["account"]), ("second", "account-b"))

    def test_late_history_choices_do_not_reopen_dismissed_history(self):
        self.history_fixture()
        self.page.locator("#hclose").click()
        self.history_choices()
        self.assertFalse(self.page.locator("#swap").is_visible())

    def test_tray_settings_and_host_tray_actions_work_end_to_end(self):
        self.open_terminal("cx")
        self.page.locator("#tab-conf").click()
        self.antigravity_config()
        self.assertEqual(self.page.locator("#start-in-tray").input_value(), "always")
        self.assertEqual(self.page.locator("#close-to-tray").input_value(), "true")

        self.page.locator("#start-in-tray").select_option("startup")
        tray_msg = self.page.evaluate("sent.filter(m => m.t === 'conf.tray').at(-1)")
        self.assertEqual((tray_msg["startInTray"], tray_msg["closeToTray"]), ("startup", True))

        self.page.locator("#close-to-tray").select_option("false")
        tray_msg2 = self.page.evaluate("sent.filter(m => m.t === 'conf.tray').at(-1)")
        self.assertEqual((tray_msg2["startInTray"], tray_msg2["closeToTray"]), ("startup", False))

        # Tray context menu toggle updates UI without clobbering settings scroll/drafts
        self.message(t="conf.tray.state", startInTray="never", closeToTray=True)
        self.assertEqual(self.page.locator("#start-in-tray").input_value(), "never")
        self.assertEqual(self.page.locator("#close-to-tray").input_value(), "true")

        # Live conf push from LLM settings command updates open [⚙ Settings] screen
        self.message(t="conf", file="test-settings.json", version="1.9.8", settings={
            "AntigravityCliPath": "", "CodexCliPath": "keep-codex", "ClaudeCliPath": "keep-claude",
            "AntigravityModel": "", "AntigravityEffort": "high", "AntigravityPermission": "",
            "StartInTray": "always", "CloseToTray": False, "Bookmarks": [], "UiLanguage": "ko"},
            catalog={"antigravity_cli": {
                "display": "Antigravity", "memoryFile": "AGENTS.md / GEMINI.md", "models": [],
                "modelsComplete": False, "modelKey": "AntigravityModel", "effortKey": "AntigravityEffort",
                "pathKey": "AntigravityCliPath", "efforts": ["low", "medium", "high", "max"],
                "supportsAccounts": True, "supportsTransfer": True, "perm": []}},
            accounts=[], detect={})
        self.assertEqual(self.page.locator("#start-in-tray").input_value(), "always")
        self.assertEqual(self.page.locator("#close-to-tray").input_value(), "false")

        # Tray menu commands: ui.newchat, hist.open, conf.open, win.shown
        self.page.evaluate("showTab('cx')")
        self.clear_messages()
        self.message(t="ui.newchat")
        self.assertTrue(self.page.evaluate("sent.some(m => m.t === 'newchat.list')"))

        self.message(t="hist.open")
        self.assertTrue(self.page.locator("#hist").is_visible())

        self.message(t="conf.open")
        self.assertFalse(self.page.locator("#hist").is_visible())
        self.assertTrue(self.page.locator("#conf").is_visible())

        self.page.evaluate("showTab('cx')")
        self.message(t="win.shown")
        self.page.clock.run_for(100)
        self.assertEqual(self.page.evaluate("active"), "cx")


if __name__ == "__main__":
    unittest.main()
