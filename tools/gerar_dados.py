#!/usr/bin/env python3
"""Gera dados.json do app Rotina.

Uso: python3 tools/gerar_dados.py agenda.json strava.json dados.json
- agenda.json: resposta crua do Google Calendar list_events (busca "Escala").
- strava.json: resposta crua do Strava list_activities (use_preferred_units=true).
Grava só o necessário: turno e loja por dia; nome, tipo, hora, distância e tempo
de cada atividade (sem local, sem mapa, sem frequência cardíaca).
"""
import json, sys
from datetime import datetime, timezone, timedelta

agenda_p, strava_p, saida_p = sys.argv[1:4]
agenda = json.load(open(agenda_p, encoding="utf-8"))
strava = json.load(open(strava_p, encoding="utf-8"))

escala = {}
for ev in agenda.get("events", []):
    s = str(ev.get("summary") or "")
    d = (ev.get("start") or {}).get("date")
    if "Escala:" not in s or not d or ev.get("status") == "cancelled":
        continue
    resto = s.split("Escala:", 1)[1].strip()
    partes = [p.strip() for p in resto.split("·")]
    escala[d] = {"turno": partes[0], "loja": partes[1] if len(partes) > 1 else ""}

ativ = []
for a in strava.get("activities", []):
    sm = a.get("summary") or {}
    ativ.append({
        "name": a.get("name", ""),
        "sport_type": a.get("sport_type", ""),
        "start_local": a.get("start_local", ""),
        "summary": {
            "distance": sm.get("distance", 0),
            "distance_display": sm.get("distance_display", ""),
            "moving_time": sm.get("moving_time", 0),
        },
    })

anterior = {}
try:
    anterior = json.load(open(saida_p, encoding="utf-8"))
except Exception:
    pass

novo = {"escala": escala, "strava": ativ}
if "plano" in anterior:
    novo["plano"] = anterior["plano"]
mudou = {k: anterior.get(k) for k in novo} != novo
agora = datetime.now(timezone(timedelta(hours=-3))).isoformat(timespec="minutes")
novo = {"atualizado": agora, **novo}
json.dump(novo, open(saida_p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("MUDOU" if mudou else "IGUAL", len(escala), "dias de escala,", len(ativ), "atividades")
