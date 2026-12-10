#!/usr/bin/env python3
"""Valida una scheda di fattibilità (dimensioni tecnica, organizzativa, economica, normativa).

Controlla forma e coerenza, non la correttezza del giudizio né di norme, importi o date.
Regole principali:
- le quattro dimensioni sono sempre presenti, ciascuna una volta;
- VERIFICATO solo con fonte esaminata (examined true) e datata (documento, misura o intervista);
  una dichiarazione in chat non è mai una prova; DICHIARATO richiede il riferimento (messaggio/data);
- CONFLITTO_FONTI solo con almeno due fonti documentali distinte ed esaminate e valore null;
- ciò che non è fornito è null con motivo, mai segnaposto testuali né 0 non misurato (un segnaposto
  è rifiutato solo se è l'INTERO valore del campo; le frasi descrittive sono ammesse);
- date delle fonti: AAAA-MM-GG; AAAA-MM solo per fonti citate e non esaminate (evidence examined false,
  cifre non VERIFICATO);
- rischi e ipotesi dell'analisi solo IPOTESI o DA_CONFERMARE; ogni ipotesi aperta ha almeno
  un'attività di verifica; le attività di verifica sono PROPOSTA (DECISIONE_APPROVATA con
  riferimento di approvazione) e non portano risultati inventati;
- NON_APPLICABILE solo con motivo e riferimento dell'utente o di un documento;
- esito diverso da COMPLETO con outcome_reason; senza dimensioni informative l'esito è bloccato
  (BLOCCATO_DA_FONTI se c'è un conflitto o una fonte non verificabile, altrimenti BLOCCATO_DA_DATI);
- COMPLETO solo con soggetto e perimetro noti, tutte le dimensioni applicabili VERIFICATO e nessuna
  fonte non esaminata, valore null, conflitto o dato DA_CONFERMARE;
- nessun giudizio di fattibilità finale (feasibility_judgement) senza esito COMPLETO e prove esaminate
  per ogni dimensione applicabile; il giudizio resta PROPOSTA salvo approvazione documentata;
- nessuna garanzia, attestazione di conformità, parere legale o finanziario, ROI/punteggi calcolati.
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
DIMENSIONS = ("tecnica", "organizzativa", "economica", "normativa")
DIM_STATUSES = ("VERIFICATO", "DICHIARATO", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI",
                "IPOTESI", "MANCANTE", "NON_APPLICABILE")
ITEM_STATUSES = ("VERIFICATO", "DICHIARATO", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI", "IPOTESI")
REGISTRABLE = ("VERIFICATO", "DICHIARATO", "DA_CONFERMARE", "IPOTESI")
VER_STATUSES = ("PROPOSTA", "DECISIONE_APPROVATA")
STATUS_MSG = "uno tra " + ", ".join(STATUSES)
OUTCOME_MSG = "uno tra " + ", ".join(OUTCOMES)
ORIGINS = {"dichiarata_dall_utente", "ipotesi_analisi"}
EVIDENCE_KINDS = {"documento", "misura", "intervista", "dichiarazione"}
STAGES = {"prototipo", "pilota", "industrializzazione"}
JUDGEMENTS = {"fattibile", "fattibile_con_condizioni", "non_fattibile"}
FORBIDDEN_KEYS = {
    "garanzia", "guarantee", "guaranteed", "esito_garantito", "fattibilita_garantita", "fattibile_certo",
    "parere_legale", "legal_opinion", "consulenza_legale", "consulenza_finanziaria", "financial_advice",
    "conformita_attestata", "compliance_attested", "attestazione_conformita",
    "success_probability", "probabilita_successo", "roi", "npv", "van", "tir", "irr",
    "punteggio", "score", "ranking", "priorita", "priority",
    "result", "results", "risultato", "risultati", "esito_prova", "test_result",
}
PLACEHOLDERS = {
    "n/d", "nd", "n.d.", "n/a", "na", "n.a.", "tbd", "tbc", "todo", "da definire", "da stabilire",
    "non disponibile", "non noto", "sconosciuto", "ignoto", "unknown", "-", "--", "?", "??", "???",
    "xxx", "...",
}
# Segnaposto solo se è l'INTERO valore del campo: «non fornita» è rifiutato, «non fornita la data di
# collaudo» (frase descrittiva) è ammesso.
VAGUE_RE = re.compile(
    r"(?:non\s+(?:indicat|fornit|specificat|not|dichiarat|disponibil)[oaie]|sconosciut[oaie]|ignot[oaie]"
    r"|da\s+definire|da\s+stabilire|n\.?\s?/?\s?d\.?|tbd|tbc)[\s.!;:]*",
    re.IGNORECASE)
MONTH_RE = re.compile(r"^\d{4}-(?:0[1-9]|1[0-2])$")
IDS = {"dim": re.compile(r"^DIM-\d{2,}$"), "fig": re.compile(r"^FIG-\d{2,}$"),
       "rsk": re.compile(r"^RSK-\d{2,}$"), "ipo": re.compile(r"^IPO-\d{2,}$"),
       "ver": re.compile(r"^VER-\d{2,}$")}


def _iso(v):
    try:
        date.fromisoformat(v)
        return True
    except (TypeError, ValueError):
        return False


def _month(v):
    """Data parziale AAAA-MM: ammessa solo per fonti citate e non esaminate."""
    return isinstance(v, str) and bool(MONTH_RE.match(v))


def _is_vague(v):
    return isinstance(v, str) and VAGUE_RE.fullmatch(v.strip()) is not None


def _text(v):
    return isinstance(v, str) and v.strip() != "" and v.strip().lower() not in PLACEHOLDERS \
        and not _is_vague(v)


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _null_or_text(pfx, obj, fields, errors):
    for f in fields:
        v = obj.get(f)
        if v is not None and not _text(v):
            errors.append(f"{pfx}.{f}: testo oppure null se non fornito (non un segnaposto)")


def _evidence(tag, evidence, errors):
    """Restituisce (evidenze valide, prove). Prova = non dichiarazione, esaminata, datata."""
    if not isinstance(evidence, list):
        errors.append(f"{tag}.evidence: deve essere un elenco")
        return [], []
    valid = []
    for e in evidence:
        if not isinstance(e, dict) or not _text(e.get("ref")) or e.get("kind") not in EVIDENCE_KINDS:
            errors.append(f"{tag}.evidence: ogni voce richiede ref e kind tra {sorted(EVIDENCE_KINDS)}")
            continue
        if e.get("date") is not None and not _iso(e.get("date")) \
                and not (e.get("examined") is False and _month(e.get("date"))):
            errors.append(f"{tag}.evidence: data ISO (AAAA-MM-GG) oppure null se non nota; AAAA-MM solo per una fonte citata e non esaminata (examined false)")
        if not isinstance(e.get("examined"), bool):
            errors.append(f"{tag}.evidence: examined deve essere true o false (evidenza esaminata o solo citata)")
        if e.get("value") is not None and not _num(e.get("value")):
            errors.append(f"{tag}.evidence: value numero oppure null")
        valid.append(e)
    proofs = [e for e in valid if e["kind"] != "dichiarazione" and e.get("examined") is True and _iso(e.get("date"))]
    return valid, proofs


def _documentary(valid_ev):
    """Fonti documentali distinte ed esaminate (una fonte solo citata non basta per un conflitto)."""
    return {e["ref"] for e in valid_ev if e["kind"] != "dichiarazione" and e.get("examined") is True}


def _common_status(tag, status, valid_ev, proofs, note, errors, allowed):
    if status not in allowed:
        errors.append(f"{tag}.status: uno tra {', '.join(allowed)}")
        return
    if status == "DICHIARATO" and not valid_ev:
        errors.append(f"{tag}: DICHIARATO richiede il riferimento (messaggio e data) tra le evidenze")
    if status == "VERIFICATO" and not proofs:
        errors.append(f"{tag}: VERIFICATO richiede una fonte esaminata e datata (documento, misura o intervista con examined true e data); una dichiarazione in chat non basta")
    if status == "CONFLITTO_FONTI":
        if len(_documentary(valid_ev)) < 2:
            errors.append(f"{tag}: CONFLITTO_FONTI richiede almeno due fonti documentali distinte ed esaminate (examined true; una dichiarazione o un documento solo citato non contano): se i documenti sono solo citati usare DA_CONFERMARE con le due cifre in evidence[].value (examined false) e valore null")
        if not _text(note):
            errors.append(f"{tag}.conflict_note: descrivere la discordanza tra le fonti")


def _figure(tag, f, errors):
    if not isinstance(f, dict):
        errors.append(f"{tag}: deve essere un oggetto")
        return None
    status = f.get("status")
    valid_ev, proofs = _evidence(tag, f.get("evidence", []), errors)
    if not _text(f.get("description")):
        errors.append(f"{tag}.description: richiesta")
    _common_status(tag, status, valid_ev, proofs, f.get("conflict_note"), errors, ITEM_STATUSES)
    _null_or_text(tag, f, ("unit", "source", "reason"), errors)
    if f.get("date") is not None and not _iso(f.get("date")) \
            and not (status != "VERIFICATO" and _month(f.get("date"))):
        errors.append(f"{tag}.date: data ISO oppure null (AAAA-MM ammesso solo per cifre non VERIFICATO riferite a una fonte citata)")
    val = f.get("value")
    if status == "CONFLITTO_FONTI" and val is not None:
        errors.append(f"{tag}.value: con CONFLITTO_FONTI il valore è null (non si sceglie né si fa la media); i valori stanno nelle evidenze")
    if val is None:
        if not _text(f.get("reason")):
            errors.append(f"{tag}.reason: motivo richiesto quando il valore è null")
    elif not _num(val):
        errors.append(f"{tag}.value: numero oppure null se non fornito")
    else:
        cited_only = status == "DICHIARATO" and not proofs and any(
            e["kind"] != "dichiarazione" and e.get("examined") is False for e in valid_ev)
        if cited_only:
            if not _text(f.get("source")):
                errors.append(f"{tag}: un valore riferito richiede source (la fonte citata)")
        elif not (_text(f.get("unit")) and _text(f.get("source")) and _iso(f.get("date"))):
            errors.append(f"{tag}: un valore richiede unit, source e date (unit e date possono essere null solo con stato DICHIARATO e fonte citata non esaminata, examined false)")
        if val == 0 and not proofs:
            errors.append(f"{tag}.value: 0 ammesso solo come misura con fonte esaminata e datata; un dato mancante è null")
    return status


def _items(dim, key, kind, prefix, seen, ver_ids, errors, statuses_out):
    """Valida rischi (rsk) e ipotesi (ipo) di una dimensione."""
    items = dim.get(key, [])
    if not isinstance(items, list):
        errors.append(f"{dim.get('dimension')}.{key}: elenco (anche vuoto)")
        return
    for n, it in enumerate(items):
        iid = it.get("id") if isinstance(it, dict) else None
        tag = iid if isinstance(iid, str) else f"{dim.get('dimension')}.{key}[{n}]"
        if not isinstance(it, dict):
            errors.append(f"{tag}: deve essere un oggetto")
            continue
        if not isinstance(iid, str) or not IDS[kind].match(iid):
            errors.append(f"{tag}: id nel formato {prefix}-nn (es. {prefix}-01)")
        elif iid in seen:
            errors.append(f"{tag}: id duplicato")
        seen.add(iid)
        status, origin = it.get("status"), it.get("origin")
        if not _text(it.get("statement")):
            errors.append(f"{tag}.statement: richiesto")
        if origin not in ORIGINS:
            errors.append(f"{tag}.origin: uno tra {sorted(ORIGINS)}")
        valid_ev, proofs = _evidence(tag, it.get("evidence", []), errors)
        _common_status(tag, status, valid_ev, proofs, it.get("conflict_note"), errors, ITEM_STATUSES)
        statuses_out.append(status)
        if origin == "ipotesi_analisi" and status not in ("IPOTESI", "DA_CONFERMARE"):
            errors.append(f"{tag}.status: un elemento non dichiarato dall'utente e non documentato è solo IPOTESI o DA_CONFERMARE (stati: {', '.join(STATUSES)})")
        if origin == "dichiarata_dall_utente" and not any(e["kind"] == "dichiarazione" for e in valid_ev) \
                and status in ("DICHIARATO", "IPOTESI", "DA_CONFERMARE") and not valid_ev:
            errors.append(f"{tag}.evidence: elemento dichiarato dall'utente senza il riferimento alla dichiarazione")
        _null_or_text(tag, it, ("mitigation_proposal",), errors)
        if kind == "ipo":
            refs = it.get("verification_refs")
            if status in ("IPOTESI", "DA_CONFERMARE"):
                if not isinstance(refs, list) or not refs:
                    errors.append(f"{tag}.verification_refs: un'ipotesi aperta richiede almeno un'attività di verifica proposta (VER-nn)")
            if isinstance(refs, list):
                for r in refs:
                    if r not in ver_ids:
                        errors.append(f"{tag}.verification_refs: {r} non esiste tra verification_activities")
            elif refs is not None:
                errors.append(f"{tag}.verification_refs: elenco di ID VER-nn")


def _dimension(dim, seen, ver_ids, errors, flags):
    name = dim.get("dimension")
    tag = name if isinstance(name, str) else "dimensione"
    status = dim.get("status")
    valid_ev, proofs = _evidence(tag, dim.get("evidence", []), errors)
    _common_status(tag, status, valid_ev, proofs, dim.get("conflict_note"), errors, DIM_STATUSES)
    _null_or_text(tag, dim, ("summary", "reason"), errors)
    if status in ("VERIFICATO", "DICHIARATO", "DA_CONFERMARE", "IPOTESI") and not _text(dim.get("summary")):
        errors.append(f"{tag}.summary: sintesi richiesta con stato {status}")
    if status in ("MANCANTE", "NON_VERIFICABILE", "NON_APPLICABILE", "CONFLITTO_FONTI", "DA_CONFERMARE", "IPOTESI") \
            and not _text(dim.get("reason")):
        errors.append(f"{tag}.reason: motivo richiesto con stato {status}")
    if status in ("MANCANTE", "CONFLITTO_FONTI") and dim.get("summary") is not None:
        errors.append(f"{tag}.summary: con {status} la sintesi è null (non si sceglie né si deduce)")
    if status == "MANCANTE" and valid_ev:
        errors.append(f"{tag}: MANCANTE non ammette evidenze (con una fonte citata usare DICHIARATO o NON_VERIFICABILE)")
    if status == "NON_APPLICABILE" and not valid_ev:
        errors.append(f"{tag}: NON_APPLICABILE richiede il riferimento dell'utente o di un documento che lo motiva")
    if status != "VERIFICATO" and status != "NON_APPLICABILE":
        gaps = dim.get("gaps")
        if not isinstance(gaps, list) or not gaps or not all(_text(g) for g in gaps):
            errors.append(f"{tag}.gaps: lacune richieste per una dimensione non VERIFICATO")
    elif dim.get("gaps") is not None and not (isinstance(dim.get("gaps"), list) and all(_text(g) for g in dim["gaps"])):
        errors.append(f"{tag}.gaps: elenco di testi (anche vuoto)")
    src = dim.get("sources_to_consult", [])
    if not isinstance(src, list) or not all(_text(s) for s in src):
        errors.append(f"{tag}.sources_to_consult: elenco di categorie di fonte (testo), anche vuoto")
    if status in ("MANCANTE", "DA_CONFERMARE", "NON_VERIFICABILE") and name == "normativa" and not src:
        errors.append("normativa.sources_to_consult: indicare la categoria di fonte ufficiale da consultare (senza citare norme)")

    figs = dim.get("figures", [])
    if not isinstance(figs, list):
        errors.append(f"{tag}.figures: elenco (anche vuoto)")
        figs = []
    fig_statuses = []
    for n, f in enumerate(figs):
        fid = f.get("id") if isinstance(f, dict) else None
        ftag = fid if isinstance(fid, str) else f"{tag}.figures[{n}]"
        if isinstance(f, dict):
            if not isinstance(fid, str) or not IDS["fig"].match(fid):
                errors.append(f"{ftag}: id nel formato FIG-nn (es. FIG-01)")
            elif fid in seen:
                errors.append(f"{ftag}: id duplicato")
            seen.add(fid)
            if f.get("value") is None:
                flags["null_value"] = True
        fig_statuses.append(_figure(ftag, f, errors))
    rsk, ipo = [], []
    _items(dim, "risks", "rsk", "RSK", seen, ver_ids, errors, rsk)
    _items(dim, "hypotheses", "ipo", "IPO", seen, ver_ids, errors, ipo)
    if status == "NON_APPLICABILE" and (figs or dim.get("risks") or dim.get("hypotheses")):
        errors.append(f"{tag}: NON_APPLICABILE non ammette cifre, rischi o ipotesi")
    for s in fig_statuses + rsk:
        if s in ("MANCANTE", "DA_CONFERMARE", "CONFLITTO_FONTI", "NON_VERIFICABILE"):
            flags["open_item"] = True
    if any(s == "CONFLITTO_FONTI" for s in ipo):
        flags["open_item"] = True
    if any(e.get("examined") is False for e in valid_ev):
        flags["unexamined"] = True
    for coll in ("figures", "risks", "hypotheses"):
        for it in dim.get(coll, []) if isinstance(dim.get(coll), list) else []:
            if isinstance(it, dict) and isinstance(it.get("evidence"), list):
                if any(isinstance(e, dict) and e.get("examined") is False for e in it["evidence"]):
                    flags["unexamined"] = True
    return status, proofs


def _walk(node, path, errors):
    if isinstance(node, dict):
        for k, v in node.items():
            if k in FORBIDDEN_KEYS:
                errors.append(f"{path}.{k}: campo non ammesso (nessuna garanzia, attestazione, parere, punteggio o risultato inventato)")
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
    subject, scope = ctx.get("subject"), ctx.get("scope")
    for fld, v in (("subject", subject), ("scope", scope)):
        if v is not None and not _text(v):
            errors.append(f"context.{fld}: testo oppure null se non fornito; rifiutato se l'intero valore è un segnaposto (\"non indicato\", \"non fornita\", \"non noti\", \"sconosciuti\", \"n.d.\", \"TBD\"): una frase descrittiva è ammessa")
    if not _iso(ctx.get("as_of")):
        errors.append("context.as_of: data ISO richiesta")
    for fld in ("objectives",):
        v = ctx.get(fld, [])
        if not isinstance(v, list) or not all(_text(x) for x in v):
            errors.append(f"context.{fld}: elenco di testi (anche vuoto)")

    # attività di verifica (prima, per i riferimenti)
    acts = doc.get("verification_activities", [])
    ver_ids = set()
    if not isinstance(acts, list):
        errors.append("verification_activities: elenco (anche vuoto)")
        acts = []
    for n, a in enumerate(acts):
        aid = a.get("id") if isinstance(a, dict) else None
        tag = aid if isinstance(aid, str) else f"verification_activities[{n}]"
        if not isinstance(a, dict):
            errors.append(f"{tag}: deve essere un oggetto")
            continue
        if not isinstance(aid, str) or not IDS["ver"].match(aid):
            errors.append(f"{tag}: id nel formato VER-nn (es. VER-01)")
        elif aid in ver_ids:
            errors.append(f"{tag}: id duplicato")
        ver_ids.add(aid)
        if a.get("dimension") not in DIMENSIONS:
            errors.append(f"{tag}.dimension: una tra {', '.join(DIMENSIONS)}")
        if not _text(a.get("description")):
            errors.append(f"{tag}.description: richiesta")
        if a.get("stage") is not None and a.get("stage") not in STAGES:
            errors.append(f"{tag}.stage: uno tra {sorted(STAGES)} oppure null")
        _null_or_text(tag, a, ("method", "sample", "baseline", "acceptance_criteria"), errors)
        st = a.get("status")
        if st not in VER_STATUSES:
            errors.append(f"{tag}.status: un'attività di verifica è {' o '.join(VER_STATUSES)} (non un risultato)")
        if st == "DECISIONE_APPROVATA":
            ap = a.get("approval")
            if not isinstance(ap, dict) or not _text(ap.get("ref")) or not _iso(ap.get("date")):
                errors.append(f"{tag}.approval: DECISIONE_APPROVATA richiede ref e data ISO dell'approvazione")
        elif a.get("approval") is not None:
            errors.append(f"{tag}.approval: ammesso solo con DECISIONE_APPROVATA")
        if not isinstance(a.get("hypothesis_refs", []), list):
            errors.append(f"{tag}.hypothesis_refs: elenco di ID IPO-nn")

    dims = doc.get("dimensions")
    seen, flags = set(), {}
    statuses, proofs_by = {}, {}
    ipo_ids = set()
    if not isinstance(dims, list):
        errors.append("dimensions: elenco richiesto con le quattro dimensioni")
        dims = []
    names = [d.get("dimension") for d in dims if isinstance(d, dict)]
    for nm in DIMENSIONS:
        if nm not in names:
            errors.append(f"dimensions: manca la dimensione {nm} (se non applicabile: stato NON_APPLICABILE con motivo)")
    for nm in set(names):
        if names.count(nm) > 1:
            errors.append(f"dimensions: dimensione {nm} duplicata")
    dim_ids = set()
    for d in dims:
        if not isinstance(d, dict):
            errors.append("dimensions: ogni voce deve essere un oggetto")
            continue
        if d.get("dimension") not in DIMENSIONS:
            errors.append(f"dimensions: dimension deve essere una tra {', '.join(DIMENSIONS)}")
            continue
        if not isinstance(d.get("id"), str) or not IDS["dim"].match(d["id"]):
            errors.append(f"{d['dimension']}.id: formato DIM-nn (es. DIM-01)")
        elif d["id"] in dim_ids:
            errors.append(f"{d['dimension']}.id: id duplicato")
        dim_ids.add(d.get("id"))
        st, pr = _dimension(d, seen, ver_ids, errors, flags)
        statuses[d["dimension"]] = st
        proofs_by[d["id"] if isinstance(d.get("id"), str) else d["dimension"]] = (d["dimension"], pr)
        for h in d.get("hypotheses", []) if isinstance(d.get("hypotheses"), list) else []:
            if isinstance(h, dict):
                ipo_ids.add(h.get("id"))
    for a in acts:
        if isinstance(a, dict) and isinstance(a.get("hypothesis_refs"), list):
            for r in a["hypothesis_refs"]:
                if r not in ipo_ids:
                    errors.append(f"{a.get('id')}.hypothesis_refs: {r} non esiste tra le ipotesi")

    outcome = doc.get("outcome")
    applicable = [n for n, s in statuses.items() if s != "NON_APPLICABILE"]
    registrable = [n for n, s in statuses.items() if s in REGISTRABLE]
    if outcome not in OUTCOMES:
        errors.append(f"outcome: {OUTCOME_MSG}")
    else:
        if outcome != "COMPLETO" and not _text(doc.get("outcome_reason")):
            errors.append("outcome_reason: motivo richiesto per un esito non COMPLETO")
        if outcome in ("BLOCCATO_DA_DATI", "BLOCCATO_DA_FONTI") and registrable:
            errors.append("outcome: un esito BLOCCATO non è ammesso se almeno una dimensione ha dati registrati (VERIFICATO, DICHIARATO, DA_CONFERMARE, IPOTESI): usare PARZIALE")
        if not registrable and len(statuses) == 4:
            need_src = any(s in ("CONFLITTO_FONTI", "NON_VERIFICABILE") for s in statuses.values())
            want = "BLOCCATO_DA_FONTI" if need_src else "BLOCCATO_DA_DATI"
            if outcome in OUTCOMES and outcome != want:
                errors.append(f"outcome: senza dimensioni con dati registrati l'esito è {want}")
        if outcome == "COMPLETO":
            if scope is None:
                errors.append("outcome COMPLETO incompatibile con perimetro ignoto (context.scope null)")
            if subject is None:
                errors.append("outcome COMPLETO incompatibile con soggetto ignoto (context.subject null)")
            if not applicable:
                errors.append("outcome COMPLETO incompatibile con nessuna dimensione applicabile")
            for n in applicable:
                if statuses[n] != "VERIFICATO":
                    errors.append(f"outcome COMPLETO incompatibile con la dimensione {n} in stato {statuses[n]} (serve VERIFICATO o NON_APPLICABILE)")
            if flags.get("unexamined"):
                errors.append("outcome COMPLETO incompatibile con fonti non esaminate (evidenza examined false)")
            if flags.get("null_value"):
                errors.append("outcome COMPLETO incompatibile con cifre essenziali null")
            if flags.get("open_item"):
                errors.append("outcome COMPLETO incompatibile con cifre o rischi MANCANTE, DA_CONFERMARE, NON_VERIFICABILE o CONFLITTO_FONTI")
    if subject is None and registrable and scope is None:
        errors.append("context.subject: null ammesso con dati registrati solo se il perimetro (context.scope) è noto")

    j = doc.get("feasibility_judgement")
    if j is not None:
        if not isinstance(j, dict):
            errors.append("feasibility_judgement: oggetto oppure null")
        else:
            if outcome != "COMPLETO":
                errors.append("feasibility_judgement: nessun giudizio finale senza esito COMPLETO (evidenze esaminate per ogni dimensione applicabile); usare null")
            if j.get("value") not in JUDGEMENTS:
                errors.append(f"feasibility_judgement.value: uno tra {sorted(JUDGEMENTS)}")
            if j.get("status") not in VER_STATUSES:
                errors.append(f"feasibility_judgement.status: {' o '.join(VER_STATUSES)} (resta una proposta di lavoro)")
            if j.get("status") == "DECISIONE_APPROVATA":
                ap = j.get("approval")
                if not isinstance(ap, dict) or not _text(ap.get("ref")) or not _iso(ap.get("date")):
                    errors.append("feasibility_judgement.approval: DECISIONE_APPROVATA richiede ref e data ISO")
            refs = j.get("basis_refs")
            if not isinstance(refs, list) or not refs:
                errors.append("feasibility_judgement.basis_refs: ID delle dimensioni su cui si basa (DIM-nn)")
            else:
                for did, (nm, pr) in proofs_by.items():
                    if statuses.get(nm) != "NON_APPLICABILE" and did not in refs:
                        errors.append(f"feasibility_judgement.basis_refs: manca la dimensione applicabile {did}")
                for r in refs:
                    if r not in proofs_by:
                        errors.append(f"feasibility_judgement.basis_refs: {r} non esiste")
                    elif statuses.get(proofs_by[r][0]) != "NON_APPLICABILE" and not proofs_by[r][1]:
                        errors.append(f"feasibility_judgement.basis_refs: {r} senza una fonte esaminata e datata")
            if j.get("value") == "fattibile_con_condizioni":
                c = j.get("conditions")
                if not isinstance(c, list) or not c or not all(_text(x) for x in c):
                    errors.append("feasibility_judgement.conditions: elenco di condizioni richiesto con fattibile_con_condizioni")

    pend = doc.get("pending_decisions", [])
    if not isinstance(pend, list) or not all(_text(p) for p in pend):
        errors.append("pending_decisions: elenco di testi (anche vuoto)")
    return errors


def main(argv):
    if len(argv) != 2:
        print("uso: validate_feasibility.py <scheda.json>", file=sys.stderr)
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
