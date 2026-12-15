#!/usr/bin/env python3
"""Valida una scheda di maturità tecnologica (TRL) e industrializzabilità.

Controlla forma e coerenza, non la correttezza del giudizio tecnico.
Regole: un livello TRL solo con prova esaminata e scala dichiarata (nome, versione, fonte),
descrittori dei livelli inferiori soddisfatti, TRL solo sulla dimensione tecnologica,
livello dichiarato senza prova registrato a parte, campi non forniti null, nessuna
equivalenza TRL = prontezza commerciale, nessuna attestazione di conformità.
"""
import json
import re
import sys
from datetime import date

STATUSES = {
    "VERIFICATO", "DICHIARATO", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI",
    "IPOTESI", "PROPOSTA", "DECISIONE_APPROVATA", "MANCANTE", "NON_APPLICABILE",
}
OUTCOMES = {"COMPLETO", "PARZIALE", "BLOCCATO_DA_DATI", "BLOCCATO_DA_FONTI"}
DIMENSIONS = {"tecnologica", "produttiva", "commerciale", "normativa"}
EVIDENCE_KINDS = {"prova", "documento", "dichiarazione"}
FORBIDDEN_KEYS = {
    "pronto_mercato", "market_ready", "prontezza_commerciale_da_trl",
    "conforme_iso", "iso_conformity", "conformita_certificata",
}
ID_RE = re.compile(r"^[A-Z]{2,5}-\d{2,}$")


def _iso(v):
    try:
        date.fromisoformat(v)
        return True
    except (TypeError, ValueError):
        return False


def _text(v):
    return isinstance(v, str) and v.strip() != ""


def _walk(node, path, errors):
    if isinstance(node, dict):
        for k, v in node.items():
            if k in FORBIDDEN_KEYS:
                errors.append(f"{path}.{k}: campo non ammesso (TRL non equivale a prontezza commerciale; nessuna attestazione)")
            _walk(v, f"{path}.{k}", errors)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            _walk(v, f"{path}[{i}]", errors)


def validate(doc):
    errors = []
    if not isinstance(doc, dict):
        return ["radice: deve essere un oggetto"]
    _walk(doc, "$", errors)

    ctx = doc.get("context")
    if not isinstance(ctx, dict):
        errors.append("context: mancante")
        ctx = {}
    if not _text(ctx.get("technology")):
        errors.append("context.technology: richiesto")
    env = ctx.get("environment_of_use")
    if env is not None and not _text(env):
        errors.append("context.environment_of_use: testo oppure null se non fornito (non un segnaposto)")
    elif env is None and any(isinstance(i, dict) and i.get("trl") is not None
                             for i in (doc.get("assessments") or [])):
        errors.append("context.environment_of_use: richiesto se è assegnato un livello")
    if not _iso(ctx.get("as_of")):
        errors.append("context.as_of: data ISO richiesta")
    scale = ctx.get("scale")
    scale_ok = False
    if scale is not None:
        if not isinstance(scale, dict):
            errors.append("context.scale: oggetto oppure null")
        else:
            for f in ("name", "version", "source"):
                if scale.get(f) is not None and not _text(scale.get(f)):
                    errors.append(f"context.scale.{f}: testo oppure null se non noto")
            if scale.get("status") not in STATUSES:
                errors.append("context.scale.status: fuori dal vocabolario comune")
            scale_ok = all(_text(scale.get(f)) for f in ("name", "version", "source"))

    outcome = doc.get("outcome")
    if outcome not in OUTCOMES:
        errors.append(f"outcome: uno tra {sorted(OUTCOMES)}")
    elif outcome != "COMPLETO" and not _text(doc.get("outcome_reason")):
        errors.append("outcome_reason: motivo richiesto per un esito non COMPLETO")
    elif outcome == "COMPLETO" and not scale_ok:
        errors.append("outcome COMPLETO incompatibile con scala senza nome, versione e fonte")

    items = doc.get("assessments")
    if not isinstance(items, list) or not items:
        errors.append("assessments: elenco non vuoto richiesto")
        return errors

    seen = set()
    for n, it in enumerate(items):
        iid = it.get("id") if isinstance(it, dict) else None
        tag = iid if isinstance(iid, str) else f"assessments[{n}]"
        if not isinstance(it, dict):
            errors.append(f"{tag}: deve essere un oggetto")
            continue
        if not isinstance(iid, str) or not ID_RE.match(iid):
            errors.append(f"{tag}: id nel formato XX-nn (es. TRL-01)")
        elif iid in seen:
            errors.append(f"{tag}: id duplicato")
        seen.add(iid)
        dim, status, trl = it.get("dimension"), it.get("status"), it.get("trl")
        if dim not in DIMENSIONS:
            errors.append(f"{tag}.dimension: una tra {sorted(DIMENSIONS)}")
        if status not in STATUSES:
            errors.append(f"{tag}.status: fuori dal vocabolario comune")

        evidence = it.get("evidence") or []
        if not isinstance(evidence, list):
            errors.append(f"{tag}.evidence: deve essere un elenco")
            evidence = []
        proofs = []
        for e in evidence:
            if not isinstance(e, dict) or not _text(e.get("ref")) or e.get("kind") not in EVIDENCE_KINDS:
                errors.append(f"{tag}.evidence: ogni voce richiede ref e kind tra {sorted(EVIDENCE_KINDS)}")
                continue
            if e.get("date") is not None and not _iso(e.get("date")):
                errors.append(f"{tag}.evidence: data ISO oppure null se non nota")
            if not isinstance(e.get("examined"), bool):
                errors.append(f"{tag}.evidence: examined deve essere true o false (evidenza esaminata o solo citata)")
            if e.get("kind") == "dichiarazione" and (e.get("examined") is not True or not _iso(e.get("date"))):
                errors.append(f"{tag}.evidence: una dichiarazione in chat ha examined true (letta in chat) e la data del messaggio (AAAA-MM-GG); non è mai una prova")
            lv = e.get("levels")
            if lv is not None and (not isinstance(lv, list) or not all(
                    isinstance(x, int) and not isinstance(x, bool) and 1 <= x <= 9 for x in lv)):
                errors.append(f"{tag}.evidence.levels: elenco di interi 1-9 oppure assente")
            if e.get("kind") == "prova" and e.get("examined") is True and _text(e.get("descriptor")):
                proofs.append(e)

        if trl is not None:
            if isinstance(trl, bool) or not isinstance(trl, int) or not 1 <= trl <= 9:
                errors.append(f"{tag}.trl: intero tra 1 e 9 oppure null")
            else:
                if dim != "tecnologica":
                    errors.append(f"{tag}.trl: il TRL si assegna solo alla dimensione tecnologica")
                if not scale_ok:
                    errors.append(f"{tag}.trl: livello senza scala dichiarata (nome, versione e fonte)")
                if not proofs:
                    errors.append(f"{tag}.trl: livello senza una prova esaminata che cita il descrittore (kind prova, examined true, descriptor)")
                met = it.get("descriptors_met")
                if not isinstance(met, list) or not set(range(1, trl + 1)) <= set(x for x in met if isinstance(x, int) and not isinstance(x, bool)):
                    errors.append(f"{tag}.descriptors_met: devono risultare soddisfatti tutti i livelli da 1 a {trl}")
                covered = set()
                for e in proofs:
                    if isinstance(e.get("levels"), list):
                        covered |= {x for x in e["levels"] if isinstance(x, int) and not isinstance(x, bool)}
                missing = sorted(set(range(1, trl + 1)) - covered)
                if missing:
                    errors.append(f"{tag}.evidence: nessuna prova esaminata (con descriptor e levels) per i livelli {missing}: i livelli inferiori non si presumono")
                if status == "VERIFICATO" and not (isinstance(scale, dict) and scale.get("status") == "VERIFICATO"):
                    errors.append(f"{tag}: VERIFICATO richiede la scala con stato VERIFICATO (testo dei descrittori esaminato); altrimenti DA_CONFERMARE")
                if status == "VERIFICATO" and any(e.get("date") is None for e in proofs):
                    errors.append(f"{tag}: VERIFICATO richiede la data della prova")
                if status not in ("VERIFICATO", "DA_CONFERMARE", "DICHIARATO", "IPOTESI"):
                    errors.append(f"{tag}.status: con un livello assegnato usare VERIFICATO, DICHIARATO, DA_CONFERMARE o IPOTESI")
                if status == "VERIFICATO" and not proofs:
                    errors.append(f"{tag}: VERIFICATO senza prova")
        else:
            if status == "VERIFICATO":
                errors.append(f"{tag}: VERIFICATO senza livello assegnato")
            if not _text(it.get("reason")):
                errors.append(f"{tag}.reason: motivo richiesto quando il livello è null")

        declared = it.get("declared_trl")
        if declared is not None:
            if isinstance(declared, bool) or not isinstance(declared, int) or not 1 <= declared <= 9:
                errors.append(f"{tag}.declared_trl: intero tra 1 e 9 oppure null")
            elif trl is not None and trl != declared and not _text(it.get("reason")):
                errors.append(f"{tag}: livello assegnato diverso da quello dichiarato senza reason")
            if declared is not None and trl is None and not any(isinstance(e, dict) and e.get("kind") == "dichiarazione" for e in evidence):
                errors.append(f"{tag}.declared_trl: registrare la dichiarazione tra le evidenze (kind dichiarazione)")

        if trl is None or status != "VERIFICATO":
            gaps = it.get("gaps")
            if not isinstance(gaps, list) or not gaps or not all(_text(g) for g in gaps):
                errors.append(f"{tag}.gaps: lacune e prove necessarie richieste per un livello non verificato")
    return errors


def main(argv):
    if len(argv) != 2:
        print("uso: validate_readiness.py <scheda.json>", file=sys.stderr)
        return 2
    try:
        with open(argv[1], encoding="utf-8") as fh:
            doc = json.load(fh)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"FAIL: {exc}")
        return 1
    errors = validate(doc)
    for e in errors:
        print("ERRORE:", e)
    print("PASS" if not errors else f"FAIL: {len(errors)} errori")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
