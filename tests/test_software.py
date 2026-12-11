"""Tests for open-source software submissions. Run: python -I -B -m unittest discover -s tests

Private-looking strings are built from fragments so that the repository's own leak scan stays at 0 hits.
"""

import json
import os
import shutil
import sys
import tempfile
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "tools"))
import check_submission as cs  # noqa: E402
import submit  # noqa: E402

GOOD = "# Weir flow\n\nA broad-crested weir passes critical flow.\n\n## What This Does NOT Show\n\nSubmerged flow.\n"
REPO_URL = "https://github.com/example-org/flood-router"
WELCOME = "Whether AI wrote the code, docs"

MINIMAL = {"type": "software", "software": {"repository_url": REPO_URL}}
FULL = {
    "schema": "floodlean-submission/1",
    "type": "software",
    "title": "A storage-routing library",
    "plain_summary": "Level-pool routing for small reservoirs, with tests against hand calculations.",
    "does_not_show": "Nothing about dam safety or real reservoirs.",
    "credit": "handle",
    "credit_name": "river-coder",
    "ai_assistance": {"used": True, "statement": "Code and tests drafted with an LLM, read and run by the author.", "builder_families": ["example"]},
    "software": {
        "repository_url": REPO_URL,
        "commit_or_tag": "v0.3.1",
        "license": "Apache-2.0",
        "language": "Rust",
        "test_command": "cargo test",
        "llm_assistance": {"used": True, "parts": ["code", "docs", "tests"], "tools_used": ["Claude", "Codex"],
                           "statement": "Every change was reviewed and the test suite run by a person."},
        "companion_proof_pack": "https://github.com/gpt-cmdr/floodproofs/tree/main/domains",
        "parity_benchmark": "https://github.com/example-org/flood-router/blob/v0.3.1/bench/README.md",
        "experimental_or_regulatory_scope": "Experimental research code. It has no regulatory approval and no P.E. seal.",
        "third_party": [{"name": "serde", "license": "MIT OR Apache-2.0", "url": "https://github.com/serde-rs/serde"}],
    },
}

# Built from fragments: each is private and must never reach a public page.
PRIVATE_LINKS = (
    "C:" + "\\Users\\someone\\flood-router",
    "D:" + "/code/flood-router",
    "/" + "home/someone/flood-router",
    "\\\\" + "fileserver\\share\\flood-router",
    "~" + "/flood-router",
    "./" + "flood-router",
    "fi" + "le:///srv/flood-router",
    "https://" + "localhost/flood-router",
    "https://" + "gitlab.internal/team/flood-router",
    "https://" + "git.corp/team/flood-router",
    "https://" + "gitserver/team/flood-router",
    "https://" + "10.0" + ".0.5/team/flood-router",
    "https://" + "[::1]/flood-router",
    "https://" + "someone:secret@github.com/example-org/flood-router",
    "https://" + "github.com/example-org/flood-router?private_token=abcdef",
)
UNSHOWABLE_LINKS = (
    "http://" + "github.com/example-org/flood-router",
    "git@" + "github.com:example-org/flood-router.git",
    "ssh://" + "github.com/example-org/flood-router",
    "flood-router on GitHub",
)


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="floodlean-test-")
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def folder(self, files, slug="flood-router"):
        root = os.path.join(self.tmp, "papers", slug)
        shutil.rmtree(root, ignore_errors=True)
        os.makedirs(root)
        for rel, data in files.items():
            path = os.path.join(root, rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            if isinstance(data, dict):
                data = json.dumps(data)
            with open(path, "wb") as fh:
                fh.write(data.encode("utf-8"))
        return root

    def findings(self, files):
        return cs.check_folder(self.folder(files)).findings

    def rules(self, files, level="BLOCK"):
        return {f["rule"] for f in self.findings(files) if f["level"] == level}

    def with_software(self, **fields):
        meta = json.loads(json.dumps(MINIMAL))
        meta["software"].update(fields)
        return {"metadata.json": meta}


class SoftwareIsWelcome(Base):
    def test_minimal_bare_repository_is_a_complete_submission(self):
        self.assertEqual(self.rules({"metadata.json": MINIMAL}), set())

    def test_full_llm_assisted_project_passes(self):
        self.assertEqual(self.rules({"metadata.json": FULL}), set())
        self.assertEqual(self.rules({"metadata.json": FULL, "manuscript.md": GOOD}), set())
        notes = [f["message"] for f in self.findings({"metadata.json": FULL}) if f["level"] == "NOTE"]
        self.assertFalse([n for n in notes if n.startswith("software.")], notes)

    def test_llm_assistance_never_blocks(self):
        for llm in ({"used": True, "parts": ["code", "docs", "tests"]}, {"used": False}, {"used": None}, {}):
            self.assertEqual(self.rules(self.with_software(llm_assistance=llm)), set(), llm)

    def test_manuscript_without_repository_still_posts(self):
        self.assertEqual(self.rules({"metadata.json": {"type": "software"}, "manuscript.md": GOOD}), set())
        self.assertIn("software.repository_url: not provided.", " ".join(f["message"] for f in self.findings(
            {"metadata.json": {"type": "software"}, "manuscript.md": GOOD})))

    def test_nothing_at_all_is_still_stopped(self):
        self.assertIn("no-work", self.rules({"metadata.json": {"type": "software"}}))
        self.assertIn("no-work", self.rules({"metadata.json": {"type": "software", "software": {"repository_url": ""}}}))

    def test_a_repository_only_counts_as_work_for_software(self):
        self.assertIn("no-work", self.rules({"metadata.json": {"type": "preprint", "software": {"repository_url": REPO_URL}}}))

    def test_missing_optional_fields_are_notes(self):
        notes = self.rules({"metadata.json": MINIMAL}, "NOTE")
        self.assertIn("not-provided", notes)
        text = " ".join(f["message"] for f in self.findings({"metadata.json": MINIMAL}))
        self.assertIn("software.commit_or_tag: not provided", text)
        self.assertIn("software.license: not provided", text)

    def test_a_pinned_link_needs_no_separate_tag(self):
        meta = self.with_software(repository_url=REPO_URL + "/tree/v0.3.1")
        self.assertNotIn("commit_or_tag", " ".join(f["message"] for f in self.findings(meta)))

    def test_malformed_software_fields_never_block(self):
        for bad in ({"software": "github"}, {"software": []},
                    {"software": {"repository_url": REPO_URL, "commit_or_tag": "not a tag!", "license": 3, "language": ["Rust"],
                                  "llm_assistance": "lots", "third_party": "serde", "zzz": 1}},
                    {"software": {"repository_url": REPO_URL, "llm_assistance": {"used": "yes", "parts": ["magic"], "tools_used": "Claude"},
                                  "third_party": ["serde", {"name": "x"}], "parity_benchmark": 5}}):
            meta = {"type": "software", **bad}
            self.assertEqual(self.rules({"metadata.json": meta, "manuscript.md": GOOD}), set(), bad)
        self.assertIn("malformed", self.rules({"metadata.json": {"type": "software", "software": "github"}, "manuscript.md": GOOD}, "NOTE"))

    def test_a_non_string_repository_url_is_ignored_not_blocked(self):
        meta = {"type": "software", "software": {"repository_url": 42}}
        self.assertEqual(self.rules({"metadata.json": meta, "manuscript.md": GOOD}), set())


class SoftwareLinks(Base):
    def test_local_and_private_repository_links_are_refused(self):
        for bad in PRIVATE_LINKS:
            rules = self.rules(self.with_software(repository_url=bad))
            self.assertIn("private-data", rules, bad)

    def test_links_that_cannot_be_shown_are_refused(self):
        for bad in UNSHOWABLE_LINKS:
            rules = self.rules(self.with_software(repository_url=bad))
            self.assertIn("software-link", rules, bad)

    def test_a_refused_repository_is_not_counted_as_the_work(self):
        self.assertIn("no-work", self.rules(self.with_software(repository_url=PRIVATE_LINKS[7])))

    def test_public_hosts_pass(self):
        for good in (REPO_URL, "https://gitlab.com/group/flood-router", "https://codeberg.org/someone/flood-router",
                     "https://github.com/example-org/flood-router.git", "https://sourceforge.net/projects/flood-router/",
                     "https://github.com:443/example-org/flood-router"):
            self.assertEqual(self.rules(self.with_software(repository_url=good)), set(), good)

    def test_other_links_are_checked_too(self):
        for key in ("companion_proof_pack", "parity_benchmark"):
            self.assertIn("private-data", self.rules(self.with_software(**{key: PRIVATE_LINKS[8]})), key)
            self.assertIn("software-link", self.rules(self.with_software(**{key: UNSHOWABLE_LINKS[0]})), key)
        third = [{"name": "upstream", "license": "MIT", "url": PRIVATE_LINKS[9]}]
        self.assertIn("private-data", self.rules(self.with_software(third_party=third)))

    def test_findings_do_not_repeat_the_private_link(self):
        bad = PRIVATE_LINKS[13]
        self.assertNotIn("secret", cs.check_folder(self.folder(self.with_software(repository_url=bad))).text())


class SoftwareHonesty(Base):
    def test_regulatory_claims_are_flagged_for_screeners(self):
        for claim in ("This model is FEMA-approved for floodplain studies.", "Endorsed by USACE for levee design.",
                      "Every release carries a P.E. seal."):
            meta = self.with_software(experimental_or_regulatory_scope=claim)
            self.assertIn("regulatory-claim", self.rules(meta, "NOTE"), claim)
            self.assertEqual(self.rules(meta), set(), claim)
        self.assertIn("regulatory-claim", self.rules({"metadata.json": MINIMAL, "manuscript.md": GOOD + "\nIt is FEMA accepted.\n"}, "NOTE"))

    def test_honest_disclaimers_are_not_flagged(self):
        for text in ("It is not FEMA-approved.", "Posting is not a P.E. seal, regulatory acceptance or endorsement by any agency.",
                     "No agency has endorsed it; it is not accepted by USACE."):
            self.assertNotIn("regulatory-claim", self.rules(self.with_software(experimental_or_regulatory_scope=text), "NOTE"), text)

    def test_a_closed_licence_is_a_note_for_screeners(self):
        meta = self.with_software(license="Proprietary")
        self.assertIn("software-license", self.rules(meta, "NOTE"))
        self.assertEqual(self.rules(meta), set())

    def test_third_party_code_without_a_licence_is_noted(self):
        meta = self.with_software(third_party=[{"name": "upstream-solver", "url": "https://github.com/example-org/upstream-solver"}])
        self.assertIn("third_party item 1 (upstream-solver): licence not stated", " ".join(f["message"] for f in self.findings(meta)))

    def test_anonymous_software_follows_the_same_rules(self):
        self.assertIn("anonymity", self.rules({"metadata.json": MINIMAL, "manuscript.md": "**Author:** Pat Example\n" + GOOD}))
        named = dict(FULL, credit="named", authors=[{"name": "Pat Example"}])
        self.assertEqual(self.rules({"metadata.json": named, "manuscript.md": "Author: Pat Example\n" + GOOD}), set())


class ExistingKindsAreUnchanged(Base):
    def test_every_older_kind_still_passes_without_software_notes(self):
        for kind in ("preprint", "lean-proof", "refutation", "evidence"):
            files = {"metadata.json": {"type": kind}, "manuscript.md": GOOD}
            if kind == "lean-proof":
                files = {"metadata.json": {"type": kind}, "lean/A.lean": "theorem t : 1 + 1 = 2 := rfl\n"}
            findings = self.findings(files)
            self.assertFalse([f for f in findings if f["level"] == "BLOCK"], kind)
            self.assertFalse([f for f in findings if "software" in f["message"]], kind)
            self.assertFalse([f for f in findings if f["rule"] == "unknown-field"], kind)

    def test_older_kinds_still_need_a_manuscript_or_lean(self):
        for kind in ("preprint", "lean-proof", "refutation", "evidence"):
            self.assertIn("no-work", self.rules({"metadata.json": {"type": kind}}), kind)

    def test_a_preprint_may_link_its_code(self):
        meta = {"type": "preprint", "software": {"repository_url": REPO_URL, "commit_or_tag": "a" * 40}}
        self.assertEqual(self.rules({"metadata.json": meta, "manuscript.md": GOOD}), set())
        self.assertIn("private-data", self.rules({"metadata.json": {"type": "preprint", "software": {"repository_url": PRIVATE_LINKS[0]}},
                                                  "manuscript.md": GOOD}))

    def test_every_kind_has_a_template_that_passes(self):
        self.assertEqual(set(submit.KINDS), {"preprint", "lean-proof", "refutation", "evidence", "software"})
        self.assertEqual(set(submit.KINDS), cs.TYPES)
        for kind in submit.KINDS:
            rep = cs.check_folder(os.path.join(REPO, "templates", kind))
            self.assertFalse(rep.blocked, rep.text())

    def test_pull_request_text_for_older_kinds_has_no_software_lines(self):
        body = submit.pr_body({"type": "preprint", "title": "T"}, cs.Report("x"))
        self.assertNotIn("Repository", body)
        self.assertIn("**Summary:** Not provided", body)


class SubmitTool(Base):
    def test_init_software(self):
        old = os.getcwd()
        os.chdir(self.tmp)
        try:
            self.assertEqual(submit.init("software", "flood-router"), 0)
        finally:
            os.chdir(old)
        target = os.path.join(self.tmp, "papers", "flood-router")
        with open(os.path.join(target, "metadata.json"), encoding="utf-8") as fh:
            meta = json.load(fh)
        self.assertEqual((meta["type"], meta["slug"]), ("software", "flood-router"))
        self.assertEqual(set(meta["software"]), cs.SOFTWARE_KEYS)
        self.assertFalse(cs.check_folder(target).blocked)

    def test_pull_request_text_shows_not_provided(self):
        body = submit.pr_body(MINIMAL, cs.Report("x"))
        self.assertIn("**Repository:** " + REPO_URL, body)
        for label in ("Commit or tag", "Project licence", "Tests", "LLM assistance", "Lean proof pack", "Parity benchmark", "Scope"):
            self.assertIn("**%s:** Not provided" % label, body)

    def test_pull_request_text_for_a_full_project(self):
        body = submit.pr_body(FULL, cs.Report("x"))
        for part in ("**Commit or tag:** v0.3.1", "**Project licence:** Apache-2.0", "**Tests:** cargo test",
                     "**LLM assistance:** Yes (code, docs, tests), with Claude, Codex. Welcome here.",
                     "**Parity benchmark:** https://github.com/example-org/flood-router/blob/v0.3.1/bench/README.md"):
            self.assertIn(part, body)

    def test_pull_request_text_never_shows_a_private_link(self):
        meta = {"type": "software", "software": {"repository_url": PRIVATE_LINKS[8], "parity_benchmark": PRIVATE_LINKS[0]}}
        body = submit.pr_body(meta, cs.Report("x"))
        self.assertNotIn("internal", body)
        self.assertNotIn("someone", body)
        self.assertIn("**Repository:** Not provided", body)

    def test_audit44_link_hardening_and_metadata_urls(self):
        # M1: non-numeric port, extended credential query/fragment params, control characters
        bad_urls = [
            "https://github.com:notaport/org/repo",
            "https://github.com:99999/org/repo",
            "https://github.com/org/repo?api_key=abc123",
            "https://github.com/org/repo?apikey=abc123",
            "https://github.com/org/repo?auth_token=abc123",
            "https://github.com/org/repo?client_secret=abc123",
            "https://github.com/org/repo?password=abc123",
            "https://github.com/org/repo?X-Amz-Signature=abc123",
            "https://github.com/org/repo#access_token=abc123",
            "https://github.com/org/repo\x1b[31m",
            "https://127.0.0.1.nip.io/org/repo",
            "https://box.tailnet.ts.net/org/repo",
        ]
        for bad in bad_urls:
            self.assertIn("private-data", self.rules({"metadata.json": {"type": "software", "software": {"repository_url": bad}}}), bad)
            body = submit.pr_body({"type": "software", "software": {"repository_url": bad}}, cs.Report("x"))
            self.assertIn("**Repository:** Not provided", body, bad)
        # Valid numeric port stays allowed
        self.assertEqual(self.rules({"metadata.json": {"type": "software", "software": {"repository_url": "https://github.com:443/org/repo"}}}), set())
        # M2: non-software metadata URL fields block private/credential links
        for field_meta in (
            {"type": "preprint", "claims": [{"id": "C1", "evidence": ["https://[::1]/secret"], "does_not_show": "x"}]},
            {"type": "preprint", "engines": [{"name": "E", "maintainer_contact": "https://" + "gitlab.internal/team"}]},
            {"type": "preprint", "credit": "named", "authors": [{"name": "A", "consent": "https://github.com/org/repo?private_token=xyz"}]},
        ):
            self.assertIn("private-data", self.rules({"metadata.json": field_meta, "manuscript.md": GOOD}), field_meta)
        # m1: omitted type with bare software.repository_url is accepted
        self.assertEqual(self.rules({"metadata.json": {"software": {"repository_url": REPO_URL}}}), set())
        # m2: punycode note
        rep_puny = cs.check_folder(self.folder({"metadata.json": {"type": "software", "software": {"repository_url": "https://xn--bcher-kva.example.org/repo"}}}))
        self.assertFalse(rep_puny.blocked)
        self.assertIn("punycode-host", {f["rule"] for f in rep_puny.findings})
        # m3: integer 1 for bool used and non-string third_party.url emit malformed notes
        rep_m3 = cs.check_folder(self.folder({"metadata.json": {"type": "software", "software": {
            "repository_url": REPO_URL,
            "llm_assistance": {"used": 1},
            "third_party": [{"name": "dep", "license": "MIT", "url": 123}],
        }}}))
        malformed = [f["message"] for f in rep_m3.findings if f["rule"] == "malformed"]
        self.assertTrue(any("used" in m for m in malformed), malformed)
        self.assertTrue(any("third_party[1].url" in m for m in malformed), malformed)
        # m4: dotless PE seal and newline field separation
        rep_m4 = cs.check_folder(self.folder({"metadata.json": {
            "type": "software",
            "abstract": "Carries a PE seal for floodplain studies.",
            "software": {"repository_url": REPO_URL, "experimental_or_regulatory_scope": "Not approved for anything"},
        }}))
        self.assertIn("regulatory-claim", {f["rule"] for f in rep_m4.findings})

    def test_coderabbit_hardening_regressions(self):
        # Non-ASCII superscript digit and giant port strings reject cleanly without ValueError
        for bad_port in (
            "https://github.com:\u00b2/org/repo",
            "https://github.com:" + ("9" * 5000) + "/org/repo",
            "https://github.com/org/repo?access%5Ftoken=abc123",
            "https://github.com/org/repo?access-token=abc123",
            "https://github.com/org/repo#api%2Dkey=abc123",
        ):
            self.assertIn("private-data", self.rules({"metadata.json": {"type": "software", "software": {"repository_url": bad_port}}}), bad_port)
        # Embedded URLs in software text fields are screened; ordinary commands pass
        self.assertIn(
            "private-data",
            self.rules({"metadata.json": {"type": "software", "software": {
                "repository_url": REPO_URL,
                "test_command": "curl https://github.com/org/repo?private_token=abc123",
            }}}),
        )
        self.assertEqual(
            self.rules({"metadata.json": {"type": "software", "software": {
                "repository_url": REPO_URL,
                "test_command": "cargo test --workspace",
            }}}),
            set(),
        )
        # Unhashable item in llm_assistance.parts does not crash check_folder or submit.pr_body
        meta_parts = {"type": "software", "software": {"repository_url": REPO_URL, "llm_assistance": {"used": "false", "parts": [{}]}}}
        rep_parts = cs.check_folder(self.folder({"metadata.json": meta_parts}))
        self.assertFalse(rep_parts.blocked)
        self.assertIn("malformed", {f["rule"] for f in rep_parts.findings})
        body = submit.pr_body(meta_parts, rep_parts)
        self.assertIn("**LLM assistance:** Not provided", body)
        # Linear-time regulatory scan on many negated lines completes quickly without quadratic blowup
        many_lines = "Not FEMA-approved.\n" * 5000
        rep_perf = cs.check_folder(self.folder({"metadata.json": {"type": "software", "software": {"repository_url": REPO_URL}}, "manuscript.md": many_lines}))
        self.assertNotIn("regulatory-claim", {f["rule"] for f in rep_perf.findings})


class Documents(unittest.TestCase):
    def read(self, *parts):
        with open(os.path.join(REPO, *parts), encoding="utf-8") as fh:
            return " ".join(fh.read().split())

    def test_llm_assisted_software_is_welcomed_everywhere(self):
        for doc in (("README.md",), ("CONTRIBUTING.md",), ("AGENTS.md",), ("SCREENING.md",), ("templates", "software", "manuscript.md")):
            self.assertIn(WELCOME, self.read(*doc), doc)
        self.assertIn("never a strike against posting", self.read("prompts", "screening-v1.md"))

    def test_screening_rules_cover_software(self):
        rules = self.read("SCREENING.md")
        for needle in ("Does the public repository exist", "reproducible tests or benchmarks", "P.E. seal", "properly licensed and credited"):
            self.assertIn(needle, rules)
        self.assertIn('"type": "software"', self.read("prompts", "screening-v1.md"))

    def test_schema_lists_every_software_field(self):
        with open(os.path.join(REPO, "publishing", "schemas", "metadata.schema.json"), encoding="utf-8") as fh:
            props = json.load(fh)["properties"]
        self.assertEqual(set(props["software"]["properties"]), cs.SOFTWARE_KEYS)
        self.assertEqual(set(props["software"]["properties"]["llm_assistance"]["properties"]["parts"]["items"]["enum"]), cs.LLM_PARTS)

    def test_template_matches_schema(self):
        with open(os.path.join(REPO, "templates", "software", "metadata.json"), encoding="utf-8") as fh:
            meta = json.load(fh)
        self.assertEqual(meta["type"], "software")
        self.assertEqual(set(meta["software"]), cs.SOFTWARE_KEYS)
        self.assertTrue(all(v in (None, [], {}) or isinstance(v, dict) for v in meta["software"].values()))


if __name__ == "__main__":
    unittest.main()
