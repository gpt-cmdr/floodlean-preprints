#!/usr/bin/env python3
"""Compile the Lean files of one submission and report what they prove. Standard library only.

  python -I -B tools/lean_check.py papers/my-proof                    on your own files
  python -I -B tools/lean_check.py papers/my-proof --sandbox          on somebody else's files (Linux, bubblewrap)

Compiling a Lean file runs code from that file. Use --sandbox for work you did not write: the compiler then
has no network, no credentials and can write only to a temporary folder.

Steps: (1) compile each file, (2) re-check the result with Lean's separate kernel checker `leanchecker`,
(3) list every theorem with its statement and the axioms it depends on, in a separate process.

Label rule: "Lean compiles" needs every file compiled and re-checked, at least one theorem, and nothing but
Lean's three standard axioms. Anything else is "Lean supplied". Neither label says the statement means what
the write-up claims. Exit code 0 whenever the check itself ran; the label carries the result. Exit code 2 means
our own tool failed, which says nothing about the proof.
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

TOOLS = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(TOOLS)
sys.path.insert(0, TOOLS)
from check_submission import strip_lean  # noqa: E402

STANDARD_AXIOMS = {"propext", "Quot.sound", "Classical.choice"}
IMPORT_RE = re.compile(r"^\s*(?:public\s+)?(?:meta\s+)?import\s+(?:all\s+)?(.+?)\s*$")
TIMEOUT = 900


def find_tool(name: str) -> str:
    home = os.environ.get("LEAN_HOME")
    if not home:
        with open(os.path.join(REPO, "lean", "lean-toolchain"), encoding="utf-8") as fh:
            folder = fh.read().strip().replace("/", "--").replace(":", "---")
        candidate = os.path.join(os.path.expanduser("~"), ".elan", "toolchains", folder)
        home = candidate if os.path.isdir(candidate) else None
    if home:
        for suffix in ("", ".exe"):
            path = os.path.join(home, "bin", name + suffix)
            if os.path.isfile(path):
                return path
    found = shutil.which(name)
    if not found:
        raise SystemExit("cannot find %r. Install the toolchain named in lean/lean-toolchain, or set LEAN_HOME." % name)
    return found


def module_of(rel: str) -> str:
    return rel[:-len(".lean")].replace(os.sep, "/").replace("/", ".")


def imports_of(path: str) -> list[str]:
    found = []
    with open(path, encoding="utf-8", errors="replace") as fh:
        text = re.sub(r"(?s)/-.*?-/", " ", fh.read())
    for line in text.splitlines():
        line = line.split("--")[0]
        if not line.strip() or line.strip() in ("prelude", "module"):
            continue
        m = IMPORT_RE.match(line)
        if not m:
            break
        found += [p.replace("«", "").replace("»", "") for p in m.group(1).split()]
    return found


def compile_order(files: dict[str, str]) -> list[str]:
    order, state = [], {}

    def visit(mod: str) -> None:
        if state.get(mod) == "done":
            return
        if state.get(mod) == "open":
            raise ValueError("the files import each other in a circle at " + mod)
        state[mod] = "open"
        for dep in imports_of(files[mod]):
            if dep in files:
                visit(dep)
        state[mod] = "done"
        order.append(mod)

    for mod in sorted(files):
        visit(mod)
    return order


def lean_path(out: str) -> str:
    packages = sorted(glob.glob(os.path.join(REPO, "lean", ".lake", "packages", "*", ".lake", "build", "lib", "lean")))
    return os.pathsep.join([out] + packages)


def run(cmd: list[str], out: str, cwd: str, sandbox: bool, writable: bool) -> tuple[int, str]:
    env = {k: v for k, v in os.environ.items() if k.upper() in ("PATH", "SYSTEMROOT", "TEMP", "TMP")}
    env["LEAN_PATH"] = lean_path(out)
    # `leanchecker` and the audit both start `lean` by name, so the toolchain must be on PATH inside the sandbox too.
    tool_bin = os.path.dirname(cmd[0])
    env["PATH"] = tool_bin + os.pathsep + env.get("PATH", "")
    if sandbox:
        bwrap = shutil.which("bwrap")
        if not bwrap:
            raise SystemExit("--sandbox needs bubblewrap (bwrap)")
        cmd = [bwrap, "--ro-bind", "/", "/", "--dev", "/dev", "--proc", "/proc", "--tmpfs", "/tmp",
               "--ro-bind", REPO, REPO, "--ro-bind", cwd, cwd, "--bind" if writable else "--ro-bind", out, out,
               "--unshare-all", "--die-with-parent", "--new-session", "--clearenv", "--setenv", "PATH", tool_bin + ":/usr/bin:/bin",
               "--setenv", "HOME", "/tmp", "--setenv", "LEAN_PATH", env["LEAN_PATH"], "--chdir", cwd, "--"] + cmd
    try:
        p = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=TIMEOUT)
        return p.returncode, (p.stdout + p.stderr).strip()
    except subprocess.TimeoutExpired:
        return 124, "stopped after %d seconds" % TIMEOUT


def as_written(path: str, name: str) -> tuple[int, str]:
    """Find the declaration in the source: its line, and its text up to the proof. Empty when not found."""
    with open(path, encoding="utf-8", errors="replace") as fh:
        text = fh.read()
    code = strip_lean(text)
    last = re.escape(name.split(".")[-1])
    m = re.search(r"(?m)^[^\S\n]*(?:@\[[^\]]*\]\s*)*(?:(?:private|protected|public|noncomputable|nonrec|meta|unsafe)\s+)*(?:theorem|lemma)\s+(?:[\w.«»'!?]+\.)?«?%s»?(?![\w'!?.])" % last, code)
    if not m:
        return 0, ""
    end = re.search(r":=|\n\s*\|", code[m.end():])
    stop = m.end() + (end.start() if end else 400)
    return code.count("\n", 0, m.start()) + 1, text[m.start():stop].strip()[:2000]


def check(folder: str, sandbox: bool) -> dict:
    root = os.path.abspath(os.path.join(folder, "lean"))
    files = {}
    for base, dirs, names in os.walk(root):
        dirs[:] = sorted(d for d in dirs if not d.startswith("."))
        for n in sorted(names):
            if n.endswith(".lean") and n != "lakefile.lean":
                full = os.path.join(base, n)
                files[module_of(os.path.relpath(full, root))] = full
    with open(os.path.join(REPO, "lean", "lean-toolchain"), encoding="utf-8") as fh:
        toolchain = fh.read().strip()
    report = {"schema": "floodlean-lean-report/1", "toolchain": toolchain, "label": "none", "files": [], "theorems": [], "problems": [],
              "tool_failure": False}
    if not files:
        return report
    report["label"] = "supplied"
    lean, checker = find_tool("lean"), find_tool("leanchecker")
    tmp = tempfile.mkdtemp(prefix="floodlean-lean-")
    out = os.path.join(tmp, "out")
    os.mkdir(out)
    try:
        try:
            order = compile_order(files)
        except ValueError as exc:
            report["problems"].append(str(exc))
            return report
        built = []
        for mod in order:
            rel = os.path.relpath(files[mod], root).replace(os.sep, "/")
            target = os.path.join(out, *mod.split("."))
            os.makedirs(os.path.dirname(target), exist_ok=True)
            code, log = run([lean, "-M", "8000", "-R", root, "-o", target + ".olean", files[mod]], out, root, sandbox, True)
            ok = code == 0 and os.path.isfile(target + ".olean")
            entry = {"file": "lean/" + rel, "module": mod, "compiled": ok, "rechecked": False, "log": log.replace(root, "lean")[-4000:]}
            report["files"].append(entry)
            if ok:
                code, log = run([checker, mod], out, root, sandbox, False)
                entry["rechecked"] = code == 0
                if code:
                    report["problems"].append("%s: the kernel re-check failed. %s" % (entry["file"], log[-500:]))
                built.append(mod)
            else:
                report["problems"].append("%s did not compile." % entry["file"])
        if built:
            code, log = run([lean, "--run", os.path.join(TOOLS, "LeanAudit.lean")] + built, out, root, sandbox, False)
            line = log.splitlines()[-1] if log else ""
            try:
                audit = json.loads(line) if code == 0 else {}
            except ValueError:
                audit = {}
            if audit.get("schema") != "floodlean-lean-audit/1":
                report["tool_failure"] = True
                report["problems"].append("our tool could not list the theorems, so this result is not about the proof: " + log[-500:])
            for item in audit.get("items", []):
                item["line"], item["as_written"] = as_written(files[item["module"]], item["name"])
                item["file"] = "lean/" + item.pop("module").replace(".", "/") + ".lean"
                extra = sorted(set(item["axioms"]) - STANDARD_AXIOMS)
                if item["kind"] == "axiom":
                    report["problems"].append("%s is assumed, not proved." % item["name"])
                elif "sorryAx" in extra:
                    report["problems"].append("%s is unfinished (`sorry`)." % item["name"])
                elif extra:
                    report["problems"].append("%s relies on extra axioms: %s." % (item["name"], ", ".join(extra)))
                report["theorems"].append(item)
        if not any(t["kind"] == "theorem" for t in report["theorems"]):
            report["problems"].append("no theorem was found.")
        if not report["problems"] and all(f["compiled"] and f["rechecked"] for f in report["files"]):
            report["label"] = "compiles"
        return report
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def as_markdown(report: dict, folder: str) -> str:
    title = {"none": "No Lean yet", "supplied": "Lean supplied", "compiles": "Lean compiles"}[report["label"]]
    lines = ["## %s: %s" % (folder, title), "", "Replayed with `%s`." % report["toolchain"], ""]
    for p in report["problems"]:
        lines.append("- " + p)
    for t in report["theorems"]:
        where = "%s:%d" % (t["file"], t["line"]) if t["line"] else t["file"]
        lines += ["", "**%s** (%s)" % (t["name"].replace("*", ""), where)]
        if t["as_written"]:
            lines += ["", "As written:", "", "~~~lean", t["as_written"].replace("~~~", "~ ~ ~"), "~~~"]
        lines += ["", "As Lean reads it, with notation spelled out:", "", "~~~lean", t["statement"].replace("~~~", "~ ~ ~"), "~~~",
                  "Axioms: " + (", ".join(t["axioms"]) or "none")]
    lines += ["", "If the two versions of a statement disagree, trust the second one. We have not confirmed that any statement matches the engineering claim."]
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    ap.add_argument("folder")
    ap.add_argument("--sandbox", action="store_true", help="required for work you did not write")
    ap.add_argument("--json", metavar="FILE")
    ap.add_argument("--expect", choices=("compiles", "supplied"), help="fail unless this is the label (used to test this tool)")
    args = ap.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    report = check(args.folder, args.sandbox)
    print(as_markdown(report, "papers/" + os.path.basename(os.path.abspath(args.folder))))
    for f in report["files"]:
        if not f["compiled"] and f["log"]:
            print("Compiler output for %s:\n%s\n" % (f["file"], f["log"]))
    if args.json:
        with open(args.json, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(report, fh, indent=2, ensure_ascii=False)
    if report["tool_failure"]:
        return 2
    return 1 if args.expect and report["label"] != args.expect else 0


if __name__ == "__main__":
    sys.exit(main())
