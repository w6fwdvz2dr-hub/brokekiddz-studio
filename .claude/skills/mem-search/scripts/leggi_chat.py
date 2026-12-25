#!/usr/bin/env python3
"""Stampa solo la conversazione da un output salvato di list_events. Uso: leggi_chat.py FILE [parola]"""
import json, sys

testo = open(sys.argv[1], encoding="utf-8").read()
parola = sys.argv[2].lower() if len(sys.argv) > 2 else ""
dati = json.loads(testo[testo.index('{"ccr"'):testo.rindex("}") + 1])["ccr"]["data"]
for e in dati:
    for chi in ("user", "assistant"):
        c = e.get(chi, {}).get("internal_anthropic_catchall", {}).get("message", {}).get("content")
        pezzi = [c] if isinstance(c, str) else [b["text"] for b in c or [] if b.get("type") == "text"]
        for t in pezzi:
            if parola in t.lower():
                print(f"[{e['created_at'][:16]}] {'dearwave' if chi == 'user' else 'Claude'}: {t[:1500]}\n")
