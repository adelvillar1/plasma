#!/usr/bin/env python3
"""Plasma documentation consistency check.

Run from the workspace root:  python3 scripts/check_docs.py

Verifies, for every member in workspace.blood (excluding `_smoke`):
  * the directory exists with `package.blood` + `src/`;
  * `package.blood` version == the library's latest git tag (`vX.Y.Z`);
  * `package.blood` version == the CATALOG.md row version;
  * README.md exists (>= 20 lines), has a `# ` title, a Contract/API heading, mentions
    the current version (vX.Y.Z or X.Y.Z) and mentions tests;
  * a `pub const VERSION: str = "..."` in src matches the package version (when present);
  * any `pub const <Stem>_COUNT: u64 = N` matches the variant count of an enum whose name
    starts with <Stem> (when present).

Exits non-zero when any check fails. Pure stdlib, no network, no writes.
"""
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def members():
    txt = open(os.path.join(ROOT, "workspace.blood")).read()
    return [m for m in re.findall(r'"([a-z0-9_]+)"', txt) if m != "_smoke"]


def catalog():
    rows = {}
    txt = open(os.path.join(ROOT, "CATALOG.md")).read()
    for m in re.finditer(r"^\| \[`([a-z0-9]+)`\][^|]*\|[^|]*\|[^|]*\|[^|]*\| v([0-9.]+) \|", txt, re.M):
        rows[m.group(1)] = m.group(2)
    return rows


def latest_tag(d):
    out = subprocess.run(["git", "-C", d, "tag", "--list"], capture_output=True, text=True).stdout.split()
    if not out:
        return ""
    out.sort(key=lambda s: [int(x) for x in re.findall(r"\d+", s)] or [0])
    return out[-1]


def enum_counts(src):
    enums = {}
    for m in re.finditer(r"pub enum (\w+)\s*\{(.*?)\n\}", src, re.S):
        name, body = m.group(1), m.group(2)
        vs = [l.strip() for l in body.splitlines() if l.strip() and not l.strip().startswith(("//", "@", "#"))]
        vs = [v for v in vs if re.match(r"^[A-Z][A-Za-z0-9_]*(\(|,|$)", v)]
        enums[name] = len(vs)
    return enums


def main():
    cat = catalog()
    bad = []
    checked = 0
    for lib in members():
        d = os.path.join(ROOT, lib)
        problems = []
        pkg = os.path.join(d, "package.blood")
        if not os.path.isdir(os.path.join(d, "src")) or not os.path.exists(pkg):
            bad.append((lib, ["missing src/ or package.blood"]))
            continue
        checked += 1
        m = re.search(r'version:\s*"([0-9.]+)"', open(pkg).read())
        ver = m.group(1) if m else ""
        if not ver:
            problems.append("package.blood has no version")
        tag = latest_tag(d)
        if tag != "v" + ver:
            problems.append(f"package version {ver} != latest tag {tag or '(none)'}")
        if cat.get(lib) != ver:
            problems.append(f"CATALOG version {cat.get(lib) or '(no row)'} != package version {ver}")
        readme = os.path.join(d, "README.md")
        if not os.path.exists(readme):
            problems.append("README.md missing")
        else:
            txt = open(readme).read()
            if txt.count("\n") + 1 < 20:
                problems.append("README.md shorter than 20 lines")
            if not re.search(r"^#\s", txt, re.M):
                problems.append("README has no '# ' title")
            if not re.search(r"^##\s*(Contract|API|Surface)", txt, re.M | re.I):
                problems.append("README has no Contract/API heading")
            if not re.search(r"\btest", txt, re.I):
                problems.append("README does not mention tests")
            if ver and not (("v" + ver) in txt or ver in txt):
                problems.append(f"README does not mention the current version {ver}")
        src = ""
        for f in sorted(os.listdir(os.path.join(d, "src"))):
            if f.endswith(".blood"):
                src += open(os.path.join(d, "src", f)).read() + "\n"
        for m in re.finditer(r'pub const VERSION:\s*str\s*=\s*"([0-9.]+)"', src):
            if ver and m.group(1) != ver:
                problems.append(f"src VERSION const {m.group(1)} != package version {ver}")
        enums = enum_counts(src)
        for m in re.finditer(r"pub const (\w+)_COUNT:\s*u64\s*=\s*(\d+)u64", src):
            stem, n = m.group(1).lower(), int(m.group(2))
            for en, cnt in enums.items():
                if (en.lower() == stem or en.lower().startswith(stem)) and cnt != n:
                    problems.append(f"{m.group(1)}_COUNT = {n} but enum {en} has {cnt} variants")
        if problems:
            bad.append((lib, problems))
    if bad:
        for lib, problems in bad:
            for p in problems:
                print(f"FAIL {lib}: {p}")
        print(f"\ncheck_docs: {len(bad)} of {checked} libraries with problems")
        return 1
    print(f"check_docs: OK ({checked} libraries: version == tag == CATALOG row, README + Contract + Testing present, VERSION/COUNT consts consistent)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
