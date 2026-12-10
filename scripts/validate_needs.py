#!/usr/bin/env python3
"""Valida una scheda di esigenze e opportunità di innovazione.

Controlla forma e coerenza, non la correttezza del giudizio.
Regole: un bisogno non dichiarato dall'utente non si deduce (solo IPOTESI o DA_CONFERMARE);
DICHIARATO richiede il riferimento alla fonte; VERIFICATO solo con fonte esaminata e datata;
CONFLITTO_FONTI per fonti discordanti; campi non forniti null (mai segnaposto né 0 non misurato);
priorità e punteggi solo con criteri dichiarati e approvati; nessun "bisogno certo";
alternativa "non intervenire" sempre presente; esito non COMPLETO con motivo;
COMPLETO incompatibile con perimetro ignoto; soggetto null solo con esito bloccato e needs vuoto;
valore riferito da fonte citata ma non esaminata: DICHIARATO, unit e date possono essere null.
"""
import json
import re
import sys
from datetime import date

STATUSES = (
    "VERIFICATO", "DICHIARATO", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI",
    "IPOTESI", "PROPOSTA", "DECISIONE_APPROVATA", "MANCANTE", "NON_APPLICABILE",
)
OUTCOMES = ("COMPLETO", "PARZIALE", "BLOCCATO_DA_DATI", "BLOCCATO_DA_FONTI")
STATUS_MSG = "uno tra " + ", ".join(STATUSES)
OUTCOME_MSG = "uno tra " + ", ".join(OUTCOMES)
KINDS = {"esigenza", "opportunita"}
ORIGINS = {"dichiarata_dall_utente", "ipotesi_analisi"}
EVIDENCE_KINDS = {"documento", "misura", "intervista", "dichiarazione"}
ALT_KINDS = {"non_intervenire", "soluzione", "altro"}
FORBIDDEN_KEYS = {
    "bisogno_certo", "bisogno_confermato", "certain_need", "need_confirmed", "esigenza_certa",
}
SCORING_KEYS = {"priorita", "priority", "punteggio", "score", "ranking", "rank"}
PLACEHOLDERS = {
    "n/d", "nd", "n.d.", "n/a", "na", "n.a.", "tbd", "tbc", "todo", "da definire", "da stabilire",
    "non disponibile", "non noto", "sconosciuto", "unknown", "-", "--", "?", "??", "???", "xxx", "...",
}
ID_RE = re.compile(r"^ESI-\d{2,}$")
ALT_RE = re.compile(r"^ALT-\d{2,}$")


def _iso(v):
    try:
        date.fromisoformat(v)
        return True
    except (TypeError, ValueError):
        return False


def _text(v):
    return isinstance(v, str) and v.strip() != "" and v.strip().lower() not in PLACEHOLDERS


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _walk(node, path, errors):
    if isinstance(node, dict):
        for k, v in node.items():
            if k in FORBIDDEN_KEYS:
                errors.append(f"{path}.{k}: campo non ammesso (nessun \"bisogno certo\": usare lo stato dalle evidenze)")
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
    subject = ctx.get("subject")
    subject_ok = _text(subject)
    scope = ctx.get("scope")
    if scope is not None and not _text(scope):
        errors.append("context.scope: testo oppure null se non fornito (non un segnaposto)")
    if not _iso(ctx.get("as_of")):
        errors.append("context.as_of: data ISO richiesta")
    criteria = ctx.get("criteria", [])
    approved = set()
    if not isinstance(criteria, list):
        errors.append("context.criteria: elenco (anche vuoto)")
        criteria = []
    for c in criteria:
        if not isinstance(c, dict) or not _text(c.get("id")) or not _text(c.get("text")) or not _text(c.get("source")) \
                or not isinstance(c.get("approved"), bool):
            errors.append("context.criteria: ogni criterio richiede id, text, source e approved (true/false)")
        elif c["approved"]:
            approved.add(c["id"])

    outcome = doc.get("outcome")
    if outcome not in OUTCOMES:
        errors.append(f"outcome: {OUTCOME_MSG}")
    elif outcome != "COMPLETO" and not _text(doc.get("outcome_reason")):
        errors.append("outcome_reason: motivo richiesto per un esito non COMPLETO")
    elif outcome == "COMPLETO" and scope is None:
        errors.append("outcome COMPLETO incompatibile con perimetro ignoto (context.scope null)")

    needs = doc.get("needs")
    if not subject_ok:
        blocked_empty = outcome in ("BLOCCATO_DA_DATI", "BLOCCATO_DA_FONTI") and isinstance(needs, list) and not needs
        if subject is None and not blocked_empty:
            errors.append("context.subject: richiesto; null ammesso solo con esito BLOCCATO_DA_DATI o BLOCCATO_DA_FONTI e needs vuoto")
        elif subject is not None:
            errors.append("context.subject: testo oppure null se non fornito (non un segnaposto)")
    if not isinstance(needs, list):
        errors.append("needs: elenco richiesto")
        needs = []
    elif not needs and outcome not in ("BLOCCATO_DA_DATI", "BLOCCATO_DA_FONTI"):
        errors.append("needs: elenco non vuoto richiesto, salvo esito BLOCCATO_DA_DATI o BLOCCATO_DA_FONTI")

    seen = set()
    for n, it in enumerate(needs):
        iid = it.get("id") if isinstance(it, dict) else None
        tag = iid if isinstance(iid, str) else f"needs[{n}]"
        if not isinstance(it, dict):
            errors.append(f"{tag}: deve essere un oggetto")
            continue
        if not isinstance(iid, str) or not ID_RE.match(iid):
            errors.append(f"{tag}: id nel formato ESI-nn (es. ESI-01)")
        elif iid in seen:
            errors.append(f"{tag}: id duplicato")
        seen.add(iid)
        status, origin = it.get("status"), it.get("origin")
        if it.get("kind") not in KINDS:
            errors.append(f"{tag}.kind: uno tra {sorted(KINDS)}")
        if not _text(it.get("statement")):
            errors.append(f"{tag}.statement: richiesto")
        if status not in STATUSES:
            errors.append(f"{tag}.status: {STATUS_MSG}")
        if origin not in ORIGINS:
            errors.append(f"{tag}.origin: uno tra {sorted(ORIGINS)}")

        evidence = it.get("evidence", [])
        if not isinstance(evidence, list):
            errors.append(f"{tag}.evidence: deve essere un elenco")
            evidence = []
        valid_ev = []
        for e in evidence:
            if not isinstance(e, dict) or not _text(e.get("ref")) or e.get("kind") not in EVIDENCE_KINDS:
                errors.append(f"{tag}.evidence: ogni voce richiede ref e kind tra {sorted(EVIDENCE_KINDS)}")
                continue
            if e.get("date") is not None and not _iso(e.get("date")):
                errors.append(f"{tag}.evidence: data ISO oppure null se non nota")
            if not isinstance(e.get("examined"), bool):
                errors.append(f"{tag}.evidence: examined deve essere true o false (evidenza esaminata o solo citata)")
            valid_ev.append(e)
        proofs = [e for e in valid_ev if e["kind"] != "dichiarazione" and e.get("examined") is True
                  and _iso(e.get("date"))]

        if origin == "ipotesi_analisi" and status not in ("IPOTESI", "DA_CONFERMARE"):
            errors.append(f"{tag}.status: un bisogno non dichiarato dall'utente non si deduce; con origine ipotesi_analisi usare IPOTESI o DA_CONFERMARE (stati: {', '.join(STATUSES)})")
        if origin == "dichiarata_dall_utente" and not any(e["kind"] == "dichiarazione" for e in valid_ev):
            errors.append(f"{tag}.evidence: esigenza dichiarata dall'utente senza il riferimento alla dichiarazione (kind dichiarazione)")
        if status == "DICHIARATO" and not valid_ev:
            errors.append(f"{tag}: DICHIARATO richiede il riferimento alla fonte tra le evidenze")
        if status == "VERIFICATO":
            if not proofs:
                errors.append(f"{tag}: VERIFICATO richiede una fonte esaminata e datata (documento, misura o intervista con examined true e data); altrimenti usare uno stato tra {', '.join(STATUSES)}")
            if origin == "ipotesi_analisi":
                errors.append(f"{tag}: VERIFICATO non ammesso per un'ipotesi dell'analisi")
        if status == "CONFLITTO_FONTI":
            if len(valid_ev) < 2:
                errors.append(f"{tag}: CONFLITTO_FONTI richiede almeno due evidenze discordanti")
            if not _text(it.get("conflict_note")):
                errors.append(f"{tag}.conflict_note: descrivere la discordanza tra le fonti")

        base = it.get("baseline")
        if not isinstance(base, dict):
            errors.append(f"{tag}.baseline: oggetto richiesto (con valori null e motivo se non fornita)")
        else:
            for f in ("description", "unit", "source", "reason"):
                if base.get(f) is not None and not _text(base.get(f)):
                    errors.append(f"{tag}.baseline.{f}: testo oppure null se non fornito (non un segnaposto)")
            if base.get("date") is not None and not _iso(base.get("date")):
                errors.append(f"{tag}.baseline.date: data ISO oppure null")
            val = base.get("value")
            if val is None:
                if not _text(base.get("reason")):
                    errors.append(f"{tag}.baseline.reason: motivo richiesto quando il valore è null")
            elif not _num(val):
                errors.append(f"{tag}.baseline.value: numero oppure null se non fornito")
            else:
                cited_only = status == "DICHIARATO" and not proofs and any(
                    e["kind"] != "dichiarazione" and e.get("examined") is False for e in valid_ev)
                if cited_only:
                    # valore riferito dall'utente da una fonte citata ma non esaminata: unit e date possono essere null
                    if not _text(base.get("source")):
                        errors.append(f"{tag}.baseline: un valore riferito richiede source (la fonte citata)")
                elif not (_text(base.get("unit")) and _text(base.get("source")) and _iso(base.get("date"))):
                    errors.append(f"{tag}.baseline: un valore richiede unit, source e date (unit e date possono essere null solo con stato DICHIARATO e fonte citata non esaminata, examined false)")
                if val == 0 and not proofs:
                    errors.append(f"{tag}.baseline.value: 0 ammesso solo come misura con fonte esaminata e datata; un dato mancante è null")

        keys = SCORING_KEYS & set(it)
        if keys:
            refs = it.get("criteria_refs")
            if not isinstance(refs, list) or not refs or not all(r in approved for r in refs):
                errors.append(f"{tag}: {sorted(keys)} non ammessi senza criteria_refs verso criteri dichiarati e approvati (context.criteria)")
        elif it.get("criteria_refs") is not None and not isinstance(it.get("criteria_refs"), list):
            errors.append(f"{tag}.criteria_refs: elenco di ID di criteri")

        if status != "VERIFICATO":
            gaps = it.get("gaps")
            if not isinstance(gaps, list) or not gaps or not all(_text(g) for g in gaps):
                errors.append(f"{tag}.gaps: lacune richieste per un'esigenza non VERIFICATO")

    alts = doc.get("alternatives")
    if not isinstance(alts, list) or not alts:
        errors.append("alternatives: elenco richiesto, con l'alternativa non_intervenire")
    else:
        for a in alts:
            if not isinstance(a, dict) or not isinstance(a.get("id"), str) or not ALT_RE.match(a["id"]) \
                    or a.get("kind") not in ALT_KINDS or not _text(a.get("description")):
                errors.append(f"alternatives: ogni voce richiede id ALT-nn, kind tra {sorted(ALT_KINDS)} e description")
            elif a.get("status") not in STATUSES:
                errors.append(f"{a['id']}.status: {STATUS_MSG}")
        if not any(isinstance(a, dict) and a.get("kind") == "non_intervenire" for a in alts):
            errors.append("alternatives: manca l'alternativa non_intervenire")

    pend = doc.get("pending_decisions", [])
    if not isinstance(pend, list) or not all(_text(p) for p in pend):
        errors.append("pending_decisions: elenco di testi (anche vuoto)")
    return errors


def main(argv):
    if len(argv) != 2:
        print("uso: validate_needs.py <scheda.json>", file=sys.stderr)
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
