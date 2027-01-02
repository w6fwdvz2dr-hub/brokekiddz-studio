"""Pezzi fissi pronti da trascinare in qualunque programma di montaggio (PNG trasparenti). Uso: python3 esporta.py"""
import os
os.environ.setdefault("LAVORO", "/tmp")
import anima
from fermi import VOCI, nome_a, LH, CW, strisce_a, cam_a, a2
Q = os.path.dirname(os.path.abspath(__file__)) + "/pezzi"; os.makedirs(Q, exist_ok=True)
anima._scatta({f"{Q}/cornice_la_porta.png": a2("LA PORTA", foto=None, cam=False), f"{Q}/cornice_la_porchetta.png": a2("LA PORCHETTA", foto=None, cam=False),
  f"{Q}/riquadro_zaza_cam.png": cam_a(), f"{Q}/carta_telefono_girato.png": strisce_a(), **{f"{Q}/nome_{v}.png": nome_a(v, CW, LH-210) for v in VOCI}})
