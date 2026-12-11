#!/usr/bin/env python3
"""Prepare and submit work to FloodLean. Written for coding agents. Standard library only; needs git and gh.

  python tools/submit.py init lean-proof my-proof     start a folder (or: preprint | refutation | evidence)
  python tools/submit.py sums papers/my-proof         record checksums of figures, data, logs and code
  python tools/submit.py check papers/my-proof        run the same checks we run
  python tools/submit.py lean papers/my-proof         compile the Lean files and list what they prove
  python tools/submit.py open papers/my-proof         show exactly what would become public; sends nothing
  python tools/submit.py open papers/my-proof --yes   open the pull request, once your person has agreed

Only `open --yes` contacts GitHub. It makes one clean commit carrying only the credit you chose, so your Git
name, email, time zone and earlier drafts are not published.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

TOOLS = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(TOOLS)
sys.path.insert(0, TOOLS)
import check_submission as cs  # noqa: E402

UPSTREAM = "gpt-cmdr/floodlean-preprints"
KINDS = ("preprint", "refutation", "evidence", "lean-proof")
SUMMED = ("figures", "data", "logs", "code")
NOTICE = (
    "The submission is public as soon as it is opened. We can take a page down, but we cannot recall copies. "
    "By submitting, you confirm that you may share this work, that anyone you name has agreed, and that it may be "
    "published under CC BY 4.0 (writing) and MIT (code and proofs). Do not include client data."
)
ANON_NOTICE = (
    "Your name will not appear on FloodLean. The GitHub account that opens the pull request stays visible there, "
    "and if that profile shows your name, people can connect the two."
)


def init(kind: str, slug: str) -> int:
    if not cs.SLUG_RE.match(slug):
        print("Use 3 to 64 lower-case letters, digits and hyphens for the name.", file=sys.stderr)
        return 2
    target = os.path.join("papers", slug)
    if os.path.exists(target):
        print("%s already exists; nothing was changed." % target, file=sys.stderr)
        return 2
    shutil.copytree(os.path.join(REPO, "templates", kind), target)
    path = os.path.join(target, "metadata.json")
    with open(path, encoding="utf-8") as fh:
        meta = json.load(fh)
    meta["slug"] = slug
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(meta, fh, indent=2, ensure_ascii=False)
        fh.write("\n")
    print("Created %s. Replace the example with your work, then run: python tools/submit.py check %s" % (target, target))
    return 0


def sums(folder: str) -> int:
    lines = []
    for rel, is_link in cs.walk(folder):
        if not is_link and rel.split("/")[0] in SUMMED and "/" in rel:
            with open(os.path.join(folder, rel), "rb") as fh:
                lines.append("%s  %s\n" % (hashlib.sha256(fh.read()).hexdigest(), rel))
    if not lines:
        print("No figures, data, logs or code to record.")
        return 0
    with open(os.path.join(folder, "SHA256SUMS.txt"), "w", encoding="utf-8", newline="\n") as fh:
        fh.writelines(lines)
    print("Recorded %d file(s) in SHA256SUMS.txt" % len(lines))
    return 0


def check(folder: str) -> int:
    rep = cs.check_folder(folder)
    print(rep.text())
    return 1 if rep.blocked else 0


def load_meta(folder: str) -> dict:
    try:
        with open(os.path.join(folder, "metadata.json"), encoding="utf-8") as fh:
            meta = json.load(fh)
        return meta if isinstance(meta, dict) else {}
    except (OSError, ValueError):
        return {}


def one_line(value, limit: int = 200) -> str:
    return " ".join(str(value or "").split())[:limit]


def credit_line(meta: dict) -> str:
    """The only identity that goes into the commit and the pull request text."""
    if meta.get("credit") == "named":
        authors = meta.get("authors") if isinstance(meta.get("authors"), list) else []
        names = [one_line(a.get("name"), 80) for a in authors if isinstance(a, dict) and a.get("name")]
        if names:
            return ", ".join(names)
    if meta.get("credit") in ("named", "handle") and meta.get("credit_name"):
        return one_line(meta["credit_name"], 80)
    return "Anonymous contributor"


def title_of(meta: dict, slug: str) -> str:
    return one_line(meta.get("title"), 160) or slug.replace("-", " ")


def pr_body(meta: dict, rep: cs.Report) -> str:
    does_not = one_line(meta.get("does_not_show"), 600)
    ai = meta.get("ai_assistance") if isinstance(meta.get("ai_assistance"), dict) else {}
    lines = [
        "**Type:** " + (meta.get("type") if meta.get("type") in cs.TYPES else "not stated"),
        "**Credit:** " + credit_line(meta),
        "**Summary:** " + (one_line(meta.get("plain_summary") or meta.get("abstract"), 1200) or "not provided"),
        "**What this does not show:** " + (does_not or "not provided"),
        "**AI use:** " + {True: "AI tools were used to produce this work.", False: "No AI tools were used."}.get(ai.get("used"), "not stated"),
        "", "Local check: no blocking findings.", "", NOTICE,
    ]
    return "\n\n".join(x for x in lines if x)


def run(cmd: list[str], cwd: str | None = None, env: dict | None = None, quiet: bool = False) -> str:
    p = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p.returncode:
        raise SystemExit("This step failed: %s\n%s" % (" ".join(cmd[:4]), (p.stderr or p.stdout).strip()[:2000]))
    return p.stdout.strip()


def make_commit(clone: str, folder: str, slug: str, meta: dict) -> None:
    """Copy the checked files in and make one commit that carries only the chosen credit."""
    target = os.path.join(clone, "papers", slug)
    shutil.rmtree(target, ignore_errors=True)
    for rel, is_link in cs.walk(folder):
        if is_link or "__pycache__" in rel.split("/"):
            continue
        dest = os.path.join(target, rel)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        shutil.copyfile(os.path.join(folder, rel), dest)
    who = credit_line(meta)
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S+0000")
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    for role in ("AUTHOR", "COMMITTER"):
        env["GIT_%s_NAME" % role] = who
        env["GIT_%s_EMAIL" % role] = "submission@floodlean.invalid"  # reserved domain: matches no real account
        env["GIT_%s_DATE" % role] = now
    base = ["git", "-c", "commit.gpgsign=false", "-c", "core.autocrlf=false", "-c", "core.hooksPath=/dev/null", "-c", "core.safecrlf=false"]
    run(base + ["add", "-A", "--", "papers/" + slug], cwd=clone)
    run(base + ["commit", "-q", "-m", "submission: " + title_of(meta, slug)], cwd=clone, env=env)


def open_pr(folder: str, yes: bool) -> int:
    folder = os.path.abspath(folder)
    slug = os.path.basename(folder)
    rep = cs.check_folder(folder)
    print(rep.text())
    if rep.blocked:
        print("\nNot submitted. Fix the BLOCK lines first.", file=sys.stderr)
        return 1
    meta = load_meta(folder)
    print("\nThis is what becomes public:")
    print("  Title   " + title_of(meta, slug))
    print("  Credit  " + credit_line(meta))
    for rel, _ in cs.walk(folder):
        print("  File    papers/%s/%s" % (slug, rel))
    print("\n" + NOTICE)
    if credit_line(meta) == "Anonymous contributor":
        print(ANON_NOTICE)
    if not yes:
        print("\nNothing was sent. Show this to the person whose work it is. If they agree, run again with --yes.")
        return 0

    login = run(["gh", "api", "user", "--jq", ".login"])
    owner = UPSTREAM.split("/")[0]
    if login != owner:
        run(["gh", "repo", "fork", UPSTREAM, "--clone=false"])
    branch = "submit/" + slug
    tmp = tempfile.mkdtemp(prefix="floodlean-submit-")
    try:
        clone = os.path.join(tmp, "repo")
        run(["git", "-c", "core.autocrlf=false", "clone", "-q", "--depth", "1", "https://github.com/%s.git" % UPSTREAM, clone])
        run(["git", "checkout", "-q", "-b", branch], cwd=clone)
        make_commit(clone, folder, slug, meta)
        remote = "https://github.com/%s/%s.git" % (login, UPSTREAM.split("/")[1])
        run(["git", "-c", "credential.helper=", "-c", "credential.helper=!gh auth git-credential", "push", "-q", remote,
             "+HEAD:refs/heads/" + branch], cwd=clone)
        head = branch if login == owner else login + ":" + branch
        existing = run(["gh", "pr", "list", "-R", UPSTREAM, "--head", branch, "--state", "open", "--json", "url", "--jq", ".[0].url // \"\""])
        url = existing or run(["gh", "pr", "create", "-R", UPSTREAM, "--base", "main", "--head", head,
                               "--title", title_of(meta, slug), "--body", pr_body(meta, rep)])
        print("\n%s: %s\nChecks start by themselves. You get an answer on that page within 24 hours." % ("Updated" if existing else "Submitted", url))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("init")
    p.add_argument("kind", choices=KINDS)
    p.add_argument("slug")
    for name in ("sums", "check", "lean", "open"):
        p = sub.add_parser(name)
        p.add_argument("folder")
        if name == "open":
            p.add_argument("--yes", action="store_true", help="the person whose work it is has agreed")
    args = ap.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    if args.cmd == "init":
        return init(args.kind, args.slug)
    if args.cmd == "sums":
        return sums(args.folder)
    if args.cmd == "check":
        return check(args.folder)
    if args.cmd == "open":
        return open_pr(args.folder, args.yes)
    import lean_check
    return lean_check.main([args.folder])


if __name__ == "__main__":
    sys.exit(main())
