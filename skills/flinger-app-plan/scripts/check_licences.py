#!/usr/bin/env python3
"""Licence check for apps built with kruz-ui-studio. Standard library only.

  python3 check_licences.py <dir>            an app: every source found must be named in THIRD-PARTY.md
  python3 check_licences.py <dir> --shared   a sample, template or starter: any source found fails

It looks in four places, because `npx shadcn add` copies code without the
library's name in it:
  1. components.json registries (@react-bits, @kokonutui, @bklit, ...)
  2. package.json dependencies (@animate-ui/react, gsap, lenis, ...)
  3. THIRD-PARTY.md entries
  4. names and URLs left in source files (comments, import paths, registry URLs)

What it cannot see: copied code with every name and comment stripped. So
the rule stays: add a THIRD-PARTY.md line the moment you install anything.
Exit code 1 when the check fails.
"""
import json
import os
import re
import sys

# name: (registry keys, npm packages, text markers)
SOURCES = {
    "React Bits": (["@react-bits"], [], [r"react-?bits", r"reactbits\.dev", r"DavidHDev"]),
    "Vengeance UI": ([], [], [r"vengeance-?ui", r"vengenceui", r"Ashutoshx7"]),
    "Animate UI": (["@animate-ui"], ["@animate-ui/react", "@animate-ui/cli"], [r"animate-ui"]),
    "Kokonut UI": (["@kokonutui"], [], [r"kokonut"]),
    "Bklit UI": (["@bklit"], [], [r"bklit"]),
    "Motion Primitives": ([], [], [r"motion-primitives", r"ibelick"]),
    "Uiverse": ([], [], [r"uiverse"]),
    "Uilora": (["@uilora"], ["uilora"], [r"uilora"]),
    "GSAP": ([], ["gsap", "@gsap/react"], []),
    "Lenis": ([], ["lenis", "@studio-freight/lenis"], []),
    "motion": ([], ["motion", "framer-motion"], []),
    "Haikei": ([], [], [r"haikei"]),
    "3dicons": ([], [], [r"3dicons"]),
}
# Copied component source: never in a shared sample, template or starter.
# React Bits and Animate UI (Commons Clause) and Uilora forbid it outright; the
# rest are kept out too, so one rule covers every copied-in library.
NEVER_SHARED = {"React Bits", "Vengeance UI", "Animate UI", "Kokonut UI", "Bklit UI",
                "Motion Primitives", "Uiverse", "Uilora"}
# npm dependencies or exported assets: allowed in shared code, with a note.
SHARED_WARN = {"GSAP": "allowed as a dependency, but see the GSAP question for Flinger",
               "Haikei": "an exported file is fine; don't ship Haikei's own designs as a pack"}

SKIP_DIRS = {"node_modules", ".git", "dist", "build", ".next", ".vercel", "coverage"}
TEXT_EXT = {".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".vue", ".svelte",
            ".css", ".scss", ".html", ".json", ".svg"}


def load_json(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def scan(root):
    found = {}  # source -> set of reasons

    def hit(name, why):
        found.setdefault(name, set()).add(why)

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            path = os.path.join(dirpath, fn)
            rel = os.path.relpath(path, root)
            if fn == "components.json":
                regs = (load_json(path) or {}).get("registries") or {}
                for name, (keys, _, _) in SOURCES.items():
                    for k in keys:
                        if k in regs:
                            hit(name, f"{rel}: registry {k}")
            if fn == "package.json":
                pkg = load_json(path) or {}
                deps = {}
                for field in ("dependencies", "devDependencies", "peerDependencies"):
                    deps.update(pkg.get(field) or {})
                for name, (_, pkgs, _) in SOURCES.items():
                    for p in pkgs:
                        if p in deps:
                            hit(name, f"{rel}: package {p}")
            if os.path.splitext(fn)[1] not in TEXT_EXT or fn == "package-lock.json":
                continue
            try:
                with open(path, encoding="utf-8", errors="ignore") as f:
                    text = f.read(400_000)
            except OSError:
                continue
            for name, (_, _, markers) in SOURCES.items():
                for m in markers:
                    if re.search(m, text, re.I):
                        hit(name, f"{rel}: mentions {m}")
                        break
    return found


def listed_in_notice(root):
    for fn in ("THIRD-PARTY.md", "THIRD_PARTY_NOTICES.md"):
        p = os.path.join(root, fn)
        if os.path.exists(p):
            with open(p, encoding="utf-8", errors="ignore") as f:
                return fn, f.read().lower()
    return None, ""


def unnamed(root):
    """[(source, why)] for every library found in an app that its THIRD-PARTY.md does not name. check.py uses this."""
    found = scan(root)
    notice, text = listed_in_notice(root)
    out = []
    for name in sorted(found):
        pat = r"(?<![\w-])" + re.escape(name.lower()) + r"(?![\w-])"
        if name == "motion":
            pat += r"(?! primitives)"
        if not re.search(pat, text):
            out.append((name, "; ".join(sorted(found[name])[:2])))
    return out


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    shared = "--shared" in sys.argv
    root = os.path.abspath(args[0] if args else ".")
    found = scan(root)
    notice, text = listed_in_notice(root)
    # Sources named only in the notice file count as used.
    for name in SOURCES:
        if re.search(r"(?<![\w-])" + re.escape(name.lower()) + r"(?![\w-])(?! primitives)", text):
            found.setdefault(name, set()).add(f"{notice}: listed")

    def named(n):
        pat = r"(?<![\w-])" + re.escape(n.lower()) + r"(?![\w-])"
        if n == "motion":
            pat += r"(?! primitives)"
        return re.search(pat, text) is not None

    failed = False
    if not found:
        print("No third-party UI sources found.")
        return 0
    for name in sorted(found):
        why = "; ".join(sorted(found[name])[:3])
        if shared:
            if name in NEVER_SHARED:
                tag = "FAIL (copied source, never in shared code)"
                failed = True
            elif name in SHARED_WARN:
                tag = "WARN (" + SHARED_WARN[name] + ")"
            else:
                tag = "ok (npm dependency or CC0 asset)"
        else:
            ok = named(name)
            tag = "ok" if ok else f"FAIL (not named in {notice or 'THIRD-PARTY.md, which is missing'})"
            failed |= not ok
        print(f"{tag:45} {name:18} {why}")
    if shared:
        print("\nShared code may depend on npm packages, but must not contain copied component source.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
