#!/usr/bin/env python3
"""Valida una scheda di progettazione di concetto (esigenze, requisiti, alternative, esperimenti).

Controlla forma e coerenza, non la correttezza del giudizio né di norme, importi o date.
Regole principali:
- esigenze solo dichiarate dall'utente o tratte da documenti; requisiti con riferimento a esigenze esistenti;
  i requisiti derivati dall'analisi sono PROPOSTA (o IPOTESI/DA_CONFERMARE), mai un dato;
- VERIFICATO solo con fonte esaminata (examined true) e datata; DICHIARATO richiede il riferimento;
  una dichiarazione in chat non è mai una prova; CONFLITTO_FONTI con almeno due fonti documentali
  distinte ed esaminate e valore null;
- ciò che non è fornito è null con motivo, mai segnaposto (rifiutati solo se sono l'INTERO valore) né 0
  non misurato; date AAAA-MM-GG (AAAA-MM o AAAA solo per fonti citate e non esaminate);
- cifre e soglie nei campi numerici (valore, unità, fonte), non nei testi descrittivi;
- alternative: cinque criteri (valore, fattibilita, costi, rischi, sostenibilita) per ciascuna, sempre
  presente non_intervenire, nessuna scelta, punteggio, ranking o raccomandazione;
- ogni ipotesi aperta e ogni valutazione IPOTESI/DA_CONFERMARE ha un esperimento minimo PROPOSTA, con
  metrica, baseline, campione e criterio di successo proposti, senza risultati;
- esito diverso da COMPLETO con outcome_reason; senza esigenze registrate l'esito è bloccato
  (BLOCCATO_DA_FONTI se una esigenza è NON_VERIFICABILE o CONFLITTO_FONTI, altrimenti BLOCCATO_DA_DATI);
- COMPLETO solo con soggetto e perimetro noti, esigenze VERIFICATO/DICHIARATO, requisiti, almeno un concetto
  oltre a non_intervenire, nessuna fonte non esaminata, cifra null o valutazione aperta;
- nessuna conclusione di merito, garanzia, parere legale o finanziario, ROI nei campi di output.
Uso, dalla radice del repository: python3 scripts/validate_concept.py <scheda.json>
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from innovation_common import *  # noqa: E402,F401,F403  (modulo comune: references/innovation-contract.md)

CRITERIA = ("valore", "fattibilita", "costi", "rischi", "sostenibilita")
ALT_ORIGINS = {"dichiarata_dall_utente", "ipotesi_analisi"}
# Alternativa segnaposto (concetto non descritto): non si crea, si aggiunge una lacuna.
ALT_PLACEHOLDER_RE = re.compile(r"non\s+descritt\w*|in\s+corso\s+di\s+definizione|da\s+definire|da\s+descrivere|da\s+precisare",
                                re.IGNORECASE)
ALT_KINDS = {"non_intervenire", "concetto", "altro"}
ASSESS_STATUSES = SLOT_STATUSES


def validate(doc):
    errors = []
    if not isinstance(doc, dict):
        return ["radice: deve essere un oggetto"]
    _walk(doc, "$", errors)
    _common_sections(doc, errors)
    subject, scope = _context(doc.get("context"), errors)
    seen, flags = set(), {}

    def exp_extra(tag, e):
        _ids_list(tag, "alternative_refs", e.get("alternative_refs"), "alt", errors)

    exp_ids, exp_list = _activities(doc.get("experiments", []), "experiments", errors, exp_extra)
    exp_by_id = {e.get("id"): e for e in exp_list if isinstance(e, dict)} if isinstance(exp_list, list) else {}
    figs = doc.get("figures", [])
    fig_statuses = _figures(figs, "document", seen, errors, flags)
    fig_ids = {f.get("id") for f in figs if isinstance(f, dict)} if isinstance(figs, list) else set()

    need_st, req_st, ipo_st, rsk_st = [], [], [], []
    needs = doc.get("needs", [])
    _items(needs, "needs", "nee", seen, errors, need_st, flags=flags)
    need_ids = {n.get("id") for n in needs if isinstance(n, dict)} if isinstance(needs, list) else set()

    def req_extra(tag, r):
        refs = _ids_list(tag, "need_refs", r.get("need_refs"), "nee", errors, required=True)
        _check_refs(tag, "need_refs", refs, need_ids, errors)
        _criterion(f"{tag}.acceptance_criteria", r.get("acceptance_criteria"), errors)

    reqs = doc.get("requirements", [])
    _items(reqs, "requirements", "req", seen, errors, req_st, flags=flags, extra=req_extra)
    req_ids = {r.get("id") for r in reqs if isinstance(r, dict)} if isinstance(reqs, list) else set()

    _items(doc.get("hypotheses", []), "hypotheses", "ipo", seen, errors, ipo_st, ver_ids=exp_ids, flags=flags)
    _items(doc.get("risks", []), "risks", "rsk", seen, errors, rsk_st, flags=flags)
    ipo_ids = {h.get("id") for h in doc.get("hypotheses", []) if isinstance(h, dict)} \
        if isinstance(doc.get("hypotheses"), list) else set()
    for a in doc.get("experiments", []) if isinstance(doc.get("experiments"), list) else []:
        if isinstance(a, dict):
            refs = _ids_list(a.get("id"), "hypothesis_refs", a.get("hypothesis_refs"), "ipo", errors, required=True)
            _check_refs(a.get("id"), "hypothesis_refs", refs, ipo_ids, errors)

    # alternative: cinque criteri per ciascuna, sempre presente non_intervenire, nessuna scelta
    alts = doc.get("alternatives", [])
    assess_st = []
    reg_needs = [x for x in need_st if x in REGISTRABLE]
    if not isinstance(alts, list):
        errors.append("alternatives: elenco (con l'alternativa non_intervenire se c'è un'esigenza registrata)")
        alts = []
    if reg_needs and not any(isinstance(a, dict) and a.get("kind") == "non_intervenire" for a in alts):
        errors.append("alternatives: manca l'alternativa non_intervenire (obbligatoria con almeno un'esigenza registrata)")
    alt_ids = set()
    for n, a in enumerate(alts):
        aid = a.get("id") if isinstance(a, dict) else None
        tag = aid if isinstance(aid, str) else f"alternatives[{n}]"
        if not isinstance(a, dict):
            errors.append(f"{tag}: deve essere un oggetto")
            continue
        if not isinstance(aid, str) or not IDS["alt"].match(aid):
            errors.append(f"{tag}: id nel formato ALT-nn")
        elif aid in alt_ids:
            errors.append(f"{tag}: id duplicato")
        alt_ids.add(aid)
        if a.get("kind") not in ALT_KINDS:
            errors.append(f"{tag}.kind: uno tra {sorted(ALT_KINDS)}")
        if a.get("kind") in ("concetto", "altro") and a.get("origin") not in ALT_ORIGINS:
            errors.append(f"{tag}.origin: uno tra {sorted(ALT_ORIGINS)} (un concetto formulato dall'analisi è ipotesi_analisi)")
        if a.get("origin") is not None and a.get("origin") not in ALT_ORIGINS:
            errors.append(f"{tag}.origin: uno tra {sorted(ALT_ORIGINS)}")
        if isinstance(a.get("description"), str) and ALT_PLACEHOLDER_RE.search(a["description"]):
            errors.append(f"{tag}.description: alternativa segnaposto (concetto non descritto): non crearla, aggiungere una lacuna in gaps")
        if not _text(a.get("description")):
            errors.append(f"{tag}.description: richiesta")
        rrefs = _ids_list(tag, "requirement_refs", a.get("requirement_refs"), "req", errors)
        _check_refs(tag, "requirement_refs", rrefs, req_ids, errors)
        if a.get("kind") == "concetto" and not rrefs:
            errors.append(f"{tag}.requirement_refs: un concetto risponde ad almeno un requisito")
        asm = a.get("assessments")
        if not isinstance(asm, list):
            errors.append(f"{tag}.assessments: elenco con i cinque criteri {', '.join(CRITERIA)}")
            continue
        got = [x.get("criterion") for x in asm if isinstance(x, dict)]
        for c in CRITERIA:
            if c not in got:
                errors.append(f"{tag}.assessments: manca il criterio {c} (se non ci sono dati: MANCANTE con motivo)")
        for c in set(got):
            if c not in CRITERIA:
                errors.append(f"{tag}.assessments: criterio {c} non ammesso (ammessi: {', '.join(CRITERIA)})")
            elif got.count(c) > 1:
                errors.append(f"{tag}.assessments: criterio {c} duplicato")
        for x in asm:
            if not isinstance(x, dict):
                errors.append(f"{tag}.assessments: ogni voce deve essere un oggetto")
                continue
            xt = f"{tag}.{x.get('criterion')}"
            st, vev, prf = _slot(xt, x, "note", errors, ASSESS_STATUSES)
            assess_st.append(st)
            if any(e.get("examined") is False for e in vev):
                flags["unexamined"] = True
            frefs = _ids_list(xt, "figure_refs", x.get("figure_refs"), "fig", errors)
            _check_refs(xt, "figure_refs", frefs, fig_ids, errors)
            erefs = _ids_list(xt, "experiment_refs", x.get("experiment_refs"), "exp", errors,
                              required=st in ("IPOTESI", "DA_CONFERMARE"))
            _check_refs(xt, "experiment_refs", erefs, exp_ids, errors)
            for r in erefs:
                exp = exp_by_id.get(r)
                if exp is not None and aid not in (exp.get("alternative_refs") or []):
                    errors.append(f"{xt}.experiment_refs: {r} non verifica questa alternativa (alternative_refs dell'esperimento senza {aid}): collegare solo un esperimento che la prova")

    for e in exp_by_id.values():
        if isinstance(e.get("alternative_refs"), list):
            _check_refs(e.get("id"), "alternative_refs", [r for r in e["alternative_refs"] if isinstance(r, str)], alt_ids, errors)

    gaps = doc.get("gaps", [])
    if not isinstance(gaps, list) or not all(_text(g) for g in gaps):
        errors.append("gaps: elenco di testi (anche vuoto)")
    _pending(doc, errors)

    # esito
    reg_needs = [s for s in need_st if s in REGISTRABLE]
    has_data = bool(reg_needs)
    blocked_src = any(s in ("NON_VERIFICABILE", "CONFLITTO_FONTI") for s in need_st)
    outcome = _basic_outcome(doc, errors, has_data, blocked_src, data_missing=not need_st)
    if not has_data and (reqs or doc.get("hypotheses") or doc.get("experiments")):
        errors.append("requirements: senza esigenze documentate o dichiarate (registrate) non si derivano requisiti, ipotesi o esperimenti")
    if outcome == "COMPLETO":
        if scope is None:
            errors.append("outcome COMPLETO incompatibile con perimetro ignoto (context.scope null)")
        if subject is None:
            errors.append("outcome COMPLETO incompatibile con soggetto ignoto (context.subject null)")
        if not need_st or any(s not in ("VERIFICATO", "DICHIARATO") for s in need_st):
            errors.append("outcome COMPLETO incompatibile con esigenze assenti o non VERIFICATO/DICHIARATO")
        if not req_st:
            errors.append("outcome COMPLETO incompatibile con l'assenza di requisiti")
        if len([a for a in alts if isinstance(a, dict)]) < 2:
            errors.append("outcome COMPLETO richiede almeno un concetto oltre a non_intervenire")
        if any(s in OPEN_STATUSES for s in assess_st):
            errors.append("outcome COMPLETO incompatibile con valutazioni MANCANTE, DA_CONFERMARE, NON_VERIFICABILE o CONFLITTO_FONTI")
        if any(s in OPEN_STATUSES for s in fig_statuses) or flags.get("null_value"):
            errors.append("outcome COMPLETO incompatibile con cifre essenziali null o non confermate")
        if any(s != "VERIFICATO" for s in fig_statuses):
            errors.append("outcome COMPLETO richiede cifre VERIFICATO (i fatti richiedono una fonte esaminata e datata)")
        if isinstance(gaps, list) and gaps:
            errors.append("outcome COMPLETO incompatibile con lacune aperte (gaps non vuoto)")
        if any(s in ("DA_CONFERMARE", "CONFLITTO_FONTI", "NON_VERIFICABILE") for s in req_st):
            errors.append("outcome COMPLETO incompatibile con requisiti DA_CONFERMARE, NON_VERIFICABILE o CONFLITTO_FONTI")
        if flags.get("unexamined"):
            errors.append("outcome COMPLETO incompatibile con fonti non esaminate (evidenza examined false)")
    return errors


def main(argv):
    return _run(argv, "validate_concept.py", validate)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
