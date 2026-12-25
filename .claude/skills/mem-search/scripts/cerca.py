#!/usr/bin/env python3
"""Cerca parole nelle note, nei testi dei lavori e nei commit del repo."""
import argparse, subprocess, unicodedata
from pathlib import Path

ESTENSIONI = {".md", ".txt", ".srt"}
CARTELLE = ["obsidian", "docs", "lavori"]


def norma(t):
    t = unicodedata.normalize("NFD", t.lower())
    return "".join(c for c in t if unicodedata.category(c) != "Mn")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("parole", nargs="+")
    p.add_argument("--una", action="store_true", help="basta una parola")
    p.add_argument("--max", type=int, default=15, help="risultati per sezione")
    a = p.parse_args()
    parole = norma(" ".join(a.parole)).split()
    if not parole:
        p.error("scrivi almeno una parola")
    ok = any if a.una else all
    radice = Path(subprocess.check_output(
        ["git", "-C", str(Path(__file__).parent), "rev-parse", "--show-toplevel"], text=True).strip())

    file = [radice / "CLAUDE.md"]
    for c in CARTELLE:
        file += [f for f in (radice / c).rglob("*")
                 if f.suffix.lower() in ESTENSIONI and "node_modules" not in f.parts]
    trovati = []
    for f in file:
        if not f.is_file():
            continue
        testo = f.read_text(encoding="utf-8", errors="replace")
        rel = str(f.relative_to(radice))
        if not ok(w in norma(rel + "\n" + testo) for w in parole):
            continue
        righe = [(sum(w in norma(r) for w in parole), n, r.strip())
                 for n, r in enumerate(testo.splitlines(), 1)]
        righe = sorted((x for x in righe if x[0]), key=lambda x: (-x[0], x[1]))
        nel_nome = sum(w in norma(rel) for w in parole)
        trovati.append(((righe[0][0] if righe else 0) + nel_nome, len(righe), rel, righe[:4]))
    trovati.sort(key=lambda x: (-x[0], -x[1], x[2]))
    print(f"NOTE E TESTI: {len(trovati)}")
    for _, _, rel, righe in trovati[:a.max]:
        print(f"\n{rel}")
        for _, n, r in righe:
            print(f"  {n}: {r[:220]}")

    log = subprocess.check_output(
        ["git", "-C", str(radice), "log", "--all", "--date=short", "--format=%h%x1f%ad%x1f%s %b%x1e"], text=True)
    commit = []
    for voce in log.split("\x1e"):
        if voce.strip():
            h, d, m = voce.strip().split("\x1f", 2)
            if ok(w in norma(m) for w in parole):
                commit.append(f"  {h} {d} {m.splitlines()[0][:200]}")
    print(f"\nCOMMIT: {len(commit)}")
    print("\n".join(commit[:a.max]))


if __name__ == "__main__":
    main()
