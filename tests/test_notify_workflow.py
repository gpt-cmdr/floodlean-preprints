"""Tests for .github/workflows/notify-submission.yml. Run: python -I -B -m unittest discover -s tests

The workflow runs with repository secrets, so these tests pin down that it never touches submitted code,
keeps a read-only token, and formats its email safely. Standard library only (no YAML parser needed).
"""
import json
import os
import re
import tempfile
import textwrap
import unittest
from unittest import mock

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORKFLOW = os.path.join(REPO, ".github", "workflows", "notify-submission.yml")


def read_workflow():
    with open(WORKFLOW, encoding="utf-8") as fh:
        return fh.read()


def extract_script(text):
    lines = text.splitlines()
    start = next(i for i, l in enumerate(lines) if l.strip() == "python3 -I -B - <<'PY'")
    end = next(i for i in range(start + 1, len(lines)) if lines[i].strip() == "PY")
    return textwrap.dedent("\n".join(lines[start + 1:end])) + "\n"


def load_script():
    ns = {"__name__": "notify_under_test"}
    exec(compile(extract_script(read_workflow()), "notify-submission.py", "exec"), ns)
    return ns


def top_level_block(text, key):
    """The lines of a top-level YAML mapping, e.g. `permissions:`."""
    out, inside = [], False
    for line in text.splitlines():
        if re.match(r"^%s:\s*$" % re.escape(key), line):
            inside = True
            continue
        if inside:
            if line and not line[0].isspace() and not line.startswith("#"):
                break
            if line.strip() and not line.strip().startswith("#"):
                out.append(line.strip())
    return out


def run_event(action="completed", conclusion="success", prs=None):
    return {"action": action, "workflow_run": {
        "event": "pull_request", "status": "completed" if action == "completed" else "queued",
        "conclusion": conclusion if action == "completed" else None,
        "pull_requests": prs or [], "head_branch": "rust-dinf", "head_sha": "abc123def4567890",
        "head_repository": {"owner": {"login": "contributor"}},
        "html_url": "https://github.com/gpt-cmdr/floodproofs-preprints/actions/runs/1",
        "display_title": "A port of a hydrology tool"}}


PULL = {"number": 6, "title": "A port of a hydrology tool\r\nBcc: someone", "html_url":
        "https://github.com/gpt-cmdr/floodproofs-preprints/pull/6", "user": {"login": "contributor"},
        "head": {"sha": "abc123def4567890"}}


class WorkflowShapeTests(unittest.TestCase):
    def setUp(self):
        self.text = read_workflow()
        self.code = "\n".join(l.split("#", 1)[0] if l.lstrip().startswith("#") else l for l in self.text.splitlines())

    def test_never_uses_pull_request_target(self):
        self.assertNotIn("pull_request_target", self.code)

    def test_runs_no_actions_and_checks_out_nothing(self):
        self.assertNotRegex(self.code, r"(?m)^\s*-?\s*uses:")
        self.assertNotIn("checkout", self.code.lower())
        self.assertNotRegex(self.code, r"\bgit (clone|fetch|worktree)\b")
        self.assertNotIn("head.sha }}", self.code)
        self.assertNotIn("head_sha }}", self.code)

    def test_least_privilege_permissions(self):
        perms = top_level_block(self.text, "permissions")
        self.assertEqual(sorted(perms), ["contents: read", "issues: read", "pull-requests: read"])
        self.assertNotRegex(self.code, r"\bwrite\b")
        self.assertNotIn("write-all", self.code)

    def test_triggers(self):
        on = top_level_block(self.text, "on")
        self.assertIn("workflow_run:", on)
        self.assertIn('workflows: ["checks"]', on)
        self.assertIn("types: [requested, completed]", on)
        self.assertIn("issues:", on)
        self.assertIn("types: [opened]", on)
        with open(os.path.join(REPO, ".github", "workflows", "checks.yml"), encoding="utf-8") as fh:
            self.assertRegex(fh.read(), r"(?m)^name: checks\s*$")

    def test_no_expressions_inside_the_script_and_secrets_only_in_env(self):
        self.assertNotIn("${{", extract_script(self.text))
        for line in self.text.splitlines():
            if "secrets." in line and not line.lstrip().startswith("#"):
                self.assertRegex(line.strip(), r"^[A-Z_]+: \$\{\{ secrets\.[A-Z_]+ \}\}$")
        self.assertNotRegex(self.code, r"[\w.+-]+@(?!resend\.dev|localhost)[\w-]+\.[\w.]+")

    def test_script_is_valid_standard_library_python(self):
        script = extract_script(self.text)
        compile(script, "notify-submission.py", "exec")
        allowed = {"html", "json", "os", "smtplib", "ssl", "sys", "urllib", "email"}
        for mod in re.findall(r"(?m)^(?:import|from)\s+([\w.]+(?:\s*,\s*[\w.]+)*)", script):
            for name in mod.split(","):
                self.assertIn(name.strip().split(".")[0], allowed)
        self.assertIn("python3 -I -B -", self.text)


class FormattingTests(unittest.TestCase):
    def setUp(self):
        self.ns = load_script()

    def test_pull_request_email(self):
        subject, text, body = self.ns["build"]("workflow_run", run_event(), "gpt-cmdr/floodproofs-preprints", pull=PULL)
        self.assertTrue(subject.startswith("[FloodProofs Submission] PR #6 (checks passed): A port of a hydrology tool"))
        self.assertNotIn("\n", subject)
        self.assertNotIn("\r", subject)
        for needle in ("https://github.com/gpt-cmdr/floodproofs-preprints/pull/6", "@contributor", "checks passed",
                       "/pull/6/files", "SCREENING.md", "actions/runs/1"):
            self.assertIn(needle, text)
        self.assertIn('<a href="https://github.com/gpt-cmdr/floodproofs-preprints/pull/6">', body)

    def test_states(self):
        build = self.ns["build"]
        req_action_req = run_event("requested")
        req_action_req["workflow_run"]["status"] = "action_required"
        cases = [(run_event("requested"), "checks running"), (req_action_req, "awaiting approval to run checks"),
                 (run_event(conclusion="failure"), "checks FAILED"),
                 (run_event(conclusion="action_required"), "awaiting approval to run checks")]
        for ev, state in cases:
            self.assertIn("(%s)" % state, build("workflow_run", ev, "o/r", pull=PULL)[0])

    def test_html_is_escaped_and_title_urls_are_not_linkified(self):
        pull = dict(PULL, title='<script>alert(1)</script> & "x"')
        _, _, body = self.ns["build"]("workflow_run", run_event(), "o/r", pull=pull)
        self.assertNotIn("<script>", body)
        self.assertIn("&lt;script&gt;", body)
        phish = dict(PULL, title="https://evil.example/phish")
        _, _, phish_body = self.ns["build"]("workflow_run", run_event(), "o/r", pull=phish)
        self.assertNotIn('href="https://evil.example/phish"', phish_body)
        self.assertIn("https://evil.example/phish", phish_body)

    def test_nullable_user_and_owner_fields(self):
        ev = {"action": "opened", "issue": {"number": 8, "title": "Deleted author", "html_url":
              "https://github.com/o/r/issues/8", "user": None, "labels": [None, {"name": "report"}]}}
        subject, text, _ = self.ns["build"]("issues", ev, "o/r")
        self.assertEqual(subject, "[FloodProofs Issue] #8: Deleted author")
        self.assertIn("@ghost", text)
        self.assertIn("report", text)
        pull = dict(PULL, user=None)
        _, pr_text, _ = self.ns["build"]("workflow_run", run_event(), "o/r", pull=pull)
        self.assertIn("@ghost", pr_text)
        run_null_owner = run_event()
        run_null_owner["workflow_run"]["head_repository"] = {"owner": None}
        self.assertEqual(self.ns["find_pull"](run_null_owner, "o/r", get=lambda p: [PULL])["number"], 6)

    def test_unknown_pull_request_still_reports(self):
        subject, text, _ = self.ns["build"]("workflow_run", run_event(), "o/r", pull=None)
        self.assertIn("PR ?", subject)
        self.assertIn("https://github.com/o/r/pulls", text)

    def test_issue_email(self):
        ev = {"action": "opened", "issue": {"number": 7, "title": "Report: wrong citation", "html_url":
              "https://github.com/o/r/issues/7", "user": {"login": "reader"}, "labels": [{"name": "report"}]}}
        subject, text, _ = self.ns["build"]("issues", ev, "o/r")
        self.assertEqual(subject, "[FloodProofs Issue] #7: Report: wrong citation")
        self.assertIn("@reader", text)
        self.assertIn("report", text)
        self.assertIsNone(self.ns["build"]("issues", {"issue": dict(ev["issue"], pull_request={})}, "o/r"))

    def test_find_pull_for_fork_runs(self):
        calls = []

        def fake_get(path):
            calls.append(path)
            return [{"number": 5, "head": {"sha": "other"}}, PULL]
        self.assertEqual(self.ns["find_pull"](run_event(), "o/r", get=fake_get)["number"], 6)
        self.assertIn("head=contributor%3Arust-dinf", calls[0])
        ev = run_event(prs=[{"number": 6}])
        self.assertEqual(self.ns["find_pull"](ev, "o/r", get=lambda p: dict(PULL, path=p))["path"], "/repos/o/r/pulls/6")

    def test_find_pull_50pr_fallback_and_sha_drift(self):
        # 50-PR fallback finds exact SHA when branch query misses
        calls = []
        def fake_fallback(path):
            calls.append(path)
            return [] if "head=" in path else [PULL]
        self.assertEqual(self.ns["find_pull"](run_event(), "o/r", get=fake_fallback)["number"], 6)
        self.assertEqual(len(calls), 2)
        self.assertIn("per_page=50", calls[1])

        # Synchronize SHA drift: branch has a unique open PR with a newer SHA
        drifted = dict(PULL, state="open", head={"sha": "newer999"})
        def fake_drift(path):
            return [drifted] if "head=" in path else []
        self.assertEqual(self.ns["find_pull"](run_event(), "o/r", get=fake_drift)["number"], 6)


class ConfigTests(unittest.TestCase):
    def setUp(self):
        self.ns = load_script()

    def test_missing_config_notices(self):
        mc = self.ns["missing_config"]
        self.assertIn("NOTIFY_EMAIL", mc({}))
        self.assertIn("RESEND_API_KEY", mc({"NOTIFY_EMAIL": "a@b.example"}))
        self.assertIn("RESEND_API_KEY", mc({"NOTIFY_EMAIL": "a@b.example", "RESEND_API_KEY": "   "}))
        self.assertIsNone(mc({"NOTIFY_EMAIL": "a@b.example", "RESEND_API_KEY": "x"}))
        self.assertIsNone(mc({"NOTIFY_EMAIL": "a@b.example", "SMTP_HOST": "smtp.example"}))
        self.assertEqual(self.ns["recipients"]({"NOTIFY_EMAIL": " a@b.example, c@d.example ,"}), ["a@b.example", "c@d.example"])

    def test_main_stays_green_without_secrets(self):
        with mock.patch("builtins.print") as out:
            self.assertEqual(self.ns["main"]({}), 0)
        self.assertTrue(out.call_args[0][0].startswith("::notice"))

    def test_direct_transports_and_gh_get(self):
        import io
        captured_req = []

        class FakeResp(io.BytesIO):
            def __enter__(self):
                return self
            def __exit__(self, *a):
                return False

        def fake_urlopen(req, timeout=30):
            captured_req.append((req, timeout))
            return FakeResp(b'{"ok": true}')

        with mock.patch.object(self.ns["urllib"].request, "urlopen", side_effect=fake_urlopen):
            with mock.patch.dict(os.environ, {"GH_TOKEN": "tok-1"}):
                self.assertEqual(self.ns["gh_get"]("/repos/o/r/pulls/6"), {"ok": True})
            self.assertEqual(captured_req[-1][0].get_header("Authorization"), "Bearer tok-1")

            self.ns["send_resend"]({"RESEND_API_KEY": " rk_test ", "NOTIFY_FROM": " Alerts <a@b.example> "},
                                   ["to@b.example"], "Subj", "Plain", "<p>Hi</p>")
            req = captured_req[-1][0]
            self.assertEqual(req.full_url, "https://api.resend.com/emails")
            self.assertEqual(req.get_header("Authorization"), "Bearer rk_test")
            body = json.loads(req.data.decode("utf-8"))
            self.assertEqual(body["from"], "Alerts <a@b.example>")
            self.assertEqual(body["to"], ["to@b.example"])

        # SMTP port 587 STARTTLS (inside context manager) and port 465 SSL
        events = []

        class FakeSMTP:
            def __init__(self, host, port, **kw):
                events.append(("init", host, port))
            def __enter__(self):
                events.append(("enter",))
                return self
            def __exit__(self, *a):
                events.append(("exit",))
                return False
            def starttls(self, context=None):
                events.append(("starttls",))
            def login(self, u, p):
                events.append(("login", u))
            def send_message(self, msg):
                events.append(("send", msg["From"], msg["To"], msg["Subject"]))

        with mock.patch.object(self.ns["smtplib"], "SMTP", FakeSMTP), \
             mock.patch.object(self.ns["smtplib"], "SMTP_SSL", FakeSMTP):
            self.ns["send_smtp"]({"SMTP_HOST": " smtp.example ", "SMTP_PORT": " 587 ",
                                  "SMTP_USERNAME": " user@example ", "SMTP_PASSWORD": "pw"},
                                 ["to@example"], "S1", "T1", "<p>H1</p>")
            self.assertLess(events.index(("enter",)), events.index(("starttls",)))
            self.assertIn(("login", "user@example"), events)
            self.assertIn(("send", "user@example", "to@example", "S1"), events)
            events.clear()
            self.ns["send_smtp"]({"SMTP_HOST": "smtp.example", "SMTP_PORT": "465",
                                  "SMTP_USERNAME": "user@example", "SMTP_PASSWORD": "pw"},
                                 ["to@example"], "S2", "T2", "<p>H2</p>")
            self.assertNotIn(("starttls",), events)
            self.assertIn(("send", "user@example", "to@example", "S2"), events)

    def test_main_sends_and_falls_back_with_smtp_code(self):
        tmp = tempfile.mkdtemp(prefix="floodlean-test-")
        path = os.path.join(tmp, "event.json")
        ev = {"action": "opened", "issue": {"number": 7, "title": "t", "user": {"login": "u"}}}
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(ev, fh)
        env = {"NOTIFY_EMAIL": "a@b.example", "RESEND_API_KEY": "k", "SMTP_HOST": "smtp.example",
               "GITHUB_EVENT_NAME": "issues", "GITHUB_REPOSITORY": "o/r", "GITHUB_EVENT_PATH": path}
        sent = []

        def boom(*a):
            raise OSError("down")

        def smtp_boom(*a):
            raise self.ns["smtplib"].SMTPResponseException(535, b"auth failed")

        self.ns["send_resend"] = boom
        self.ns["send_smtp"] = lambda e, to, s, t, h: sent.append((to, s))
        with mock.patch("builtins.print"):
            self.assertEqual(self.ns["main"](env), 0)
        self.assertEqual(sent, [(["a@b.example"], "[FloodProofs Issue] #7: t")])
        self.ns["send_smtp"] = smtp_boom
        with mock.patch("builtins.print") as out:
            self.assertEqual(self.ns["main"](env), 1)
        self.assertIn("::error", out.call_args[0][0])
        self.assertIn("535", out.call_args[0][0])
        os.remove(path)
        os.rmdir(tmp)


if __name__ == "__main__":
    unittest.main()
