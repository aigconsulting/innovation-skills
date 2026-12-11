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
import json
import re
import sys
from datetime import date

STATUSES = (
    "VERIFICATO", "DICHIARATO", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI",
    "IPOTESI", "PROPOSTA", "DECISIONE_APPROVATA", "MANCANTE", "NON_APPLICABILE",
)
OUTCOMES = ("COMPLETO", "PARZIALE", "BLOCCATO_DA_DATI", "BLOCCATO_DA_FONTI")
SLOT_STATUSES = ("VERIFICATO", "DICHIARATO", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI",
                 "IPOTESI", "MANCANTE", "NON_APPLICABILE")
ITEM_STATUSES = ("VERIFICATO", "DICHIARATO", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI", "IPOTESI")
REGISTRABLE = ("VERIFICATO", "DICHIARATO", "DA_CONFERMARE", "IPOTESI")
OPEN_STATUSES = ("MANCANTE", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI")
VER_STATUSES = ("PROPOSTA", "DECISIONE_APPROVATA")
EVIDENCE_KINDS = {"documento", "misura", "intervista", "dichiarazione"}
OUTCOME_MSG = "uno tra " + ", ".join(OUTCOMES)
PLACEHOLDERS = {
    "n/d", "nd", "n.d.", "n/a", "na", "n.a.", "tbd", "tbc", "todo", "da definire", "da stabilire",
    "non disponibile", "non noto", "sconosciuto", "ignoto", "unknown", "-", "--", "?", "??", "???",
    "xxx", "...",
}
# Segnaposto rifiutato solo se è l'INTERO valore del campo.
VAGUE_RE = re.compile(
    r"(?:non\s+(?:indicat|fornit|specificat|not|dichiarat|disponibil)[oaie]|sconosciut[oaie]|ignot[oaie]"
    r"|da\s+definire|da\s+stabilire|n\.?\s?/?\s?d\.?|tbd|tbc)[\s.!;:]*",
    re.IGNORECASE)
MONTH_RE = re.compile(r"^\d{4}-(?:0[1-9]|1[0-2])$")
YEAR_RE = re.compile(r"^\d{4}$")
# Cifre con unità nei campi descrittivi: valore, unità e fonte stanno nei campi numerici.
FIGURE_IN_TEXT_RE = re.compile(
    r"\d[\d.,]*\s*(?:%|€|eur\b|euro\b|k€|mesi\b|mese\b|giorni\b|settimane\b|anni\b|ore\b|kg\b|mm\b|cm\b|ms\b)",
    re.IGNORECASE)
# Conclusioni di merito, scelte e garanzie: non compaiono nei campi di output.
MERIT_RE = re.compile(
    r"(?<!\w)(?:raccomand\w+|si\s+consiglia|consigliamo|consigliabile|conviene|da\s+preferire|preferibile"
    r"|da\s+scegliere|va\s+scelt\w+|(?:l'|la\s+|lo\s+)?(?:opzione|alternativa|soluzione|modalità)\s+"
    r"(?:migliore|ideale|vincente|ottimale)|la\s+migliore|è\s+la\s+scelta|garantit\w+|garantisc\w+|garantiamo"
    r"|sicuramente|certamente|senza\s+dubbio|funzioner[àa]|avr[àa]\s+successo|è\s+fattibile|è\s+conveniente)(?!\w)",
    re.IGNORECASE)
FORBIDDEN_KEYS = {
    "garanzia", "guarantee", "guaranteed", "esito_garantito", "fattibilita_garantita", "fattibile_certo",
    "parere_legale", "legal_opinion", "consulenza_legale", "consulenza_finanziaria", "financial_advice",
    "conformita_attestata", "compliance_attested", "attestazione_conformita",
    "success_probability", "probabilita_successo", "roi", "npv", "van", "tir", "irr",
    "punteggio", "score", "scores", "ranking", "priorita", "priority", "weight", "peso",
    "raccomandazione", "recommendation", "recommended", "raccomandata", "scelta", "selected", "selezionata",
    "opzione_scelta", "alternativa_scelta", "alternativa_raccomandata", "opzione_raccomandata",
    "preferred", "preferita", "winner", "vincente", "best", "migliore",
    "result", "results", "risultato", "risultati", "esito_prova", "test_result", "esito_esperimento",
}
IDS = {k: re.compile(r"^" + v + r"-\d{2,}$") for k, v in {
    "fig": "FIG", "rsk": "RSK", "ipo": "IPO", "ver": "VER", "nee": "NEE", "req": "REQ", "alt": "ALT",
    "exp": "EXP", "opt": "OPT", "pre": "PRE", "fab": "FAB", "prf": "PRF"}.items()}
PFX = {"fig": "FIG", "rsk": "RSK", "ipo": "IPO", "ver": "VER", "nee": "NEE", "req": "REQ", "alt": "ALT",
       "exp": "EXP", "opt": "OPT", "pre": "PRE", "fab": "FAB", "prf": "PRF"}
ORIGINS = {
    "rsk": {"dichiarata_dall_utente", "ipotesi_analisi"},
    "ipo": {"dichiarata_dall_utente", "ipotesi_analisi"},
    "pre": {"dichiarata_dall_utente", "ipotesi_analisi"},
    "nee": {"dichiarata_dall_utente", "da_documento"},
    "fab": {"dichiarata_dall_utente", "da_documento"},
    "req": {"dichiarata_dall_utente", "da_documento", "derivata_da_esigenza"},
}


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


def _no_figures(pfx, obj, fields, errors):
    for f in fields:
        v = obj.get(f)
        if isinstance(v, str) and FIGURE_IN_TEXT_RE.search(v):
            errors.append(f"{pfx}.{f}: nessuna cifra con unità nel testo: usare i campi numerici (valore, unità, fonte)")


def _ids_list(tag, field, v, kind, errors, required=False):
    """Elenco di ID del tipo indicato (formato); restituisce la lista valida."""
    if v is None or v == []:
        if required:
            errors.append(f"{tag}.{field}: almeno un ID {PFX[kind]}-nn richiesto")
        return []
    if not isinstance(v, list) or not all(isinstance(x, str) and IDS[kind].match(x) for x in v):
        errors.append(f"{tag}.{field}: elenco di ID {PFX[kind]}-nn")
        return []
    return v


def _check_refs(tag, field, refs, existing, errors):
    for r in refs:
        if r not in existing:
            errors.append(f"{tag}.{field}: {r} non esiste nel documento")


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
                and not (e.get("examined") is False and (_month(e.get("date")) or (isinstance(e.get("date"), str) and YEAR_RE.match(e["date"])))):
            errors.append(f"{tag}.evidence: data ISO (AAAA-MM-GG) oppure null se non nota; AAAA-MM o AAAA solo per una fonte citata e non esaminata (examined false)")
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


def _approval(tag, obj, errors):
    ap = obj.get("approval")
    if obj.get("status") == "DECISIONE_APPROVATA":
        if not isinstance(ap, dict) or not _text(ap.get("ref")) or not _iso(ap.get("date")):
            errors.append(f"{tag}.approval: DECISIONE_APPROVATA richiede ref e data ISO dell'approvazione")
    elif ap is not None:
        errors.append(f"{tag}.approval: ammesso solo con DECISIONE_APPROVATA")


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


def _slot(tag, obj, text_key, errors, allowed=SLOT_STATUSES):
    """Voce con stato, testo (sintesi/nota), motivo ed evidenze. Restituisce (status, valid_ev, proofs)."""
    status = obj.get("status")
    valid_ev, proofs = _evidence(tag, obj.get("evidence", []), errors)
    _common_status(tag, status, valid_ev, proofs, obj.get("conflict_note"), errors, allowed)
    _null_or_text(tag, obj, (text_key, "reason"), errors)
    if status in ("VERIFICATO", "DICHIARATO", "DA_CONFERMARE", "IPOTESI") and not _text(obj.get(text_key)):
        errors.append(f"{tag}.{text_key}: testo richiesto con stato {status}")
    if status in ("MANCANTE", "NON_VERIFICABILE", "NON_APPLICABILE", "CONFLITTO_FONTI", "DA_CONFERMARE", "IPOTESI") \
            and not _text(obj.get("reason")):
        errors.append(f"{tag}.reason: motivo richiesto con stato {status}")
    if status in ("MANCANTE", "CONFLITTO_FONTI") and obj.get(text_key) is not None:
        errors.append(f"{tag}.{text_key}: con {status} il testo è null (non si sceglie né si deduce)")
    if status == "MANCANTE" and valid_ev:
        errors.append(f"{tag}: MANCANTE non ammette evidenze (con una fonte citata usare DICHIARATO o NON_VERIFICABILE)")
    if status == "NON_APPLICABILE" and not valid_ev:
        errors.append(f"{tag}: NON_APPLICABILE richiede il riferimento dell'utente o di un documento che lo motiva")
    return status, valid_ev, proofs


def _gaps(tag, obj, status, errors):
    if status not in ("VERIFICATO", "NON_APPLICABILE"):
        g = obj.get("gaps")
        if not isinstance(g, list) or not g or not all(_text(x) for x in g):
            errors.append(f"{tag}.gaps: lacune richieste per una voce non VERIFICATO")
    elif obj.get("gaps") is not None and not (isinstance(obj["gaps"], list) and all(_text(x) for x in obj["gaps"])):
        errors.append(f"{tag}.gaps: elenco di testi (anche vuoto)")


def _figure(tag, f, errors):
    if not isinstance(f, dict):
        errors.append(f"{tag}: deve essere un oggetto")
        return None
    status = f.get("status")
    valid_ev, proofs = _evidence(tag, f.get("evidence", []), errors)
    if not _text(f.get("description")):
        errors.append(f"{tag}.description: richiesta")
    _no_figures(tag, f, ("description",), errors)
    _common_status(tag, status, valid_ev, proofs, f.get("conflict_note"), errors, ITEM_STATUSES)
    _null_or_text(tag, f, ("unit", "source", "reason"), errors)
    if f.get("date") is not None and not _iso(f.get("date")) \
            and not (status != "VERIFICATO" and (_month(f.get("date")) or (isinstance(f.get("date"), str) and YEAR_RE.match(f["date"])))):
        errors.append(f"{tag}.date: data ISO oppure null (AAAA-MM o AAAA ammessi solo per cifre non VERIFICATO riferite a una fonte citata)")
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


def _figures(figs, label, seen, errors, flags):
    """Valida un elenco di cifre; restituisce gli stati."""
    if not isinstance(figs, list):
        errors.append(f"{label}.figures: elenco (anche vuoto)")
        return []
    out = []
    for n, f in enumerate(figs):
        fid = f.get("id") if isinstance(f, dict) else None
        ftag = fid if isinstance(fid, str) else f"{label}.figures[{n}]"
        if isinstance(f, dict):
            if not isinstance(fid, str) or not IDS["fig"].match(fid):
                errors.append(f"{ftag}: id nel formato FIG-nn (es. FIG-01)")
            elif fid in seen:
                errors.append(f"{ftag}: id duplicato")
            seen.add(fid)
            if f.get("value") is None:
                flags["null_value"] = True
            if any(isinstance(e, dict) and e.get("examined") is False for e in (f.get("evidence") or [])
                   if isinstance(f.get("evidence"), list)):
                flags["unexamined"] = True
        out.append(_figure(ftag, f, errors))
    return out


def _criterion(tag, c, errors):
    """Criterio di accettazione o di successo: sempre una proposta, soglia numerica separata dal testo."""
    if c is None:
        return
    if not isinstance(c, dict):
        errors.append(f"{tag}: oggetto (text, metric, threshold, unit, status) oppure null")
        return
    _null_or_text(tag, c, ("text", "metric", "unit"), errors)
    _no_figures(tag, c, ("text", "metric"), errors)
    if c.get("text") is None and c.get("metric") is None and c.get("threshold") is None:
        errors.append(f"{tag}: criterio vuoto (usare null per l'intero criterio)")
    th = c.get("threshold")
    if th is not None:
        if not _num(th):
            errors.append(f"{tag}.threshold: numero oppure null")
        elif not _text(c.get("unit")):
            errors.append(f"{tag}.unit: una soglia richiede l'unità")
    if c.get("status") not in VER_STATUSES:
        errors.append(f"{tag}.status: un criterio è {' o '.join(VER_STATUSES)} (mai un fatto)")
    _approval(tag, c, errors)


def _items(items, label, kind, seen, errors, statuses_out, ver_ids=None, flags=None, extra=None):
    """Valida un elenco di voci con id, origine, stato ed evidenze (rischi, ipotesi, prerequisiti, esigenze, requisiti)."""
    if not isinstance(items, list):
        errors.append(f"{label}: elenco (anche vuoto)")
        return
    needs_ver = kind in ("ipo", "pre")
    allowed = ITEM_STATUSES + (("PROPOSTA", "DECISIONE_APPROVATA") if kind == "req" else ())
    for n, it in enumerate(items):
        iid = it.get("id") if isinstance(it, dict) else None
        tag = iid if isinstance(iid, str) else f"{label}[{n}]"
        if not isinstance(it, dict):
            errors.append(f"{tag}: deve essere un oggetto")
            continue
        if not isinstance(iid, str) or not IDS[kind].match(iid):
            errors.append(f"{tag}: id nel formato {PFX[kind]}-nn (es. {PFX[kind]}-01)")
        elif iid in seen:
            errors.append(f"{tag}: id duplicato")
        seen.add(iid)
        status, origin = it.get("status"), it.get("origin")
        if not _text(it.get("statement")):
            errors.append(f"{tag}.statement: richiesto")
        _no_figures(tag, it, ("statement",), errors)
        if origin not in ORIGINS[kind]:
            errors.append(f"{tag}.origin: uno tra {sorted(ORIGINS[kind])}")
        valid_ev, proofs = _evidence(tag, it.get("evidence", []), errors)
        _common_status(tag, status, valid_ev, proofs, it.get("conflict_note"), errors, allowed)
        if kind == "req":
            _approval(tag, it, errors)
        statuses_out.append(status)
        if origin == "ipotesi_analisi" and status not in ("IPOTESI", "DA_CONFERMARE"):
            errors.append(f"{tag}.status: un elemento non dichiarato dall'utente e non documentato è solo IPOTESI o DA_CONFERMARE")
        if origin == "derivata_da_esigenza" and status not in ("PROPOSTA", "DECISIONE_APPROVATA", "IPOTESI", "DA_CONFERMARE"):
            errors.append(f"{tag}.status: un requisito derivato dall'analisi è PROPOSTA (o DECISIONE_APPROVATA con approvazione, IPOTESI, DA_CONFERMARE), non un dato")
        if origin == "dichiarata_dall_utente" and not valid_ev:
            errors.append(f"{tag}.evidence: elemento dichiarato dall'utente senza il riferimento alla dichiarazione")
        if any(e.get("examined") is False for e in valid_ev) and flags is not None:
            flags["unexamined"] = True
        _null_or_text(tag, it, ("mitigation_proposal",), errors)
        if needs_ver:
            refs = it.get("verification_refs")
            if status in ("IPOTESI", "DA_CONFERMARE") and (not isinstance(refs, list) or not refs):
                errors.append(f"{tag}.verification_refs: una voce aperta richiede almeno un'attività di verifica proposta (ID dell'elenco di verifiche o esperimenti)")
            if isinstance(refs, list):
                _check_refs(tag, "verification_refs", refs, ver_ids or set(), errors)
            elif refs is not None:
                errors.append(f"{tag}.verification_refs: elenco di ID")
        if extra:
            extra(tag, it)


def _walk(node, path, errors):
    if isinstance(node, dict):
        for k, v in node.items():
            if k in FORBIDDEN_KEYS or k in EXTRA_FORBIDDEN:
                errors.append(f"{path}.{k}: campo non ammesso (nessuna garanzia, scelta, parere, punteggio, proprietà o risultato inventato)")
            _walk(v, f"{path}.{k}", errors)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            _walk(v, f"{path}[{i}]", errors)
    elif isinstance(node, str):
        m = MERIT_RE.search(node)
        if m:
            errors.append(f"{path}: conclusione di merito, scelta o garanzia non ammessa nei campi di output («{m.group(0)}»): la scheda presenta opzioni e limiti, la decisione spetta all'utente")
        for rx in EXTRA_TEXT_RES:
            m = rx.search(node)
            if m:
                errors.append(f"{path}: contenuto non ammesso («{m.group(0)}»): {EXTRA_TEXT_MSG}")


def _context(ctx, errors):
    if not isinstance(ctx, dict):
        errors.append("context: mancante")
        ctx = {}
    subject, scope = ctx.get("subject"), ctx.get("scope")
    for fld, v in (("subject", subject), ("scope", scope)):
        if v is not None and not _text(v):
            errors.append(f"context.{fld}: testo oppure null se non fornito; rifiutato se l'intero valore è un segnaposto (\"non indicato\", \"non fornita\", \"non noti\", \"sconosciuti\", \"n.d.\", \"TBD\"): una frase descrittiva è ammessa")
    if not _iso(ctx.get("as_of")):
        errors.append("context.as_of: data ISO richiesta")
    v = ctx.get("objectives", [])
    if not isinstance(v, list) or not all(_text(x) for x in v):
        errors.append("context.objectives: elenco di testi (anche vuoto)")
    return subject, scope


def _activities(acts, label, errors, extra=None):
    """Attività di verifica / esperimenti: sempre proposte, senza risultati. Restituisce gli ID."""
    kind = "ver" if label == "verification_activities" else "exp"
    ids = set()
    if not isinstance(acts, list):
        errors.append(f"{label}: elenco (anche vuoto)")
        return ids, []
    for n, a in enumerate(acts):
        aid = a.get("id") if isinstance(a, dict) else None
        tag = aid if isinstance(aid, str) else f"{label}[{n}]"
        if not isinstance(a, dict):
            errors.append(f"{tag}: deve essere un oggetto")
            continue
        if not isinstance(aid, str) or not IDS[kind].match(aid):
            errors.append(f"{tag}: id nel formato {PFX[kind]}-nn")
        elif aid in ids:
            errors.append(f"{tag}: id duplicato")
        ids.add(aid)
        if not _text(a.get("description")):
            errors.append(f"{tag}.description: richiesta")
        _null_or_text(tag, a, ("method", "sample", "baseline", "metric"), errors)
        _no_figures(tag, a, ("description", "method", "sample", "baseline", "metric"), errors)
        _criterion(f"{tag}.acceptance_criteria", a.get("acceptance_criteria"), errors)
        st = a.get("status")
        if st not in VER_STATUSES:
            errors.append(f"{tag}.status: un'attività di verifica è {' o '.join(VER_STATUSES)} (non un risultato)")
        _approval(tag, a, errors)
        if extra:
            extra(tag, a)
    return ids, acts


def _basic_outcome(doc, errors, has_data, blocked_src):
    """Regole comuni sull'esito. Restituisce l'esito se valido, altrimenti None."""
    outcome = doc.get("outcome")
    if outcome not in OUTCOMES:
        errors.append(f"outcome: {OUTCOME_MSG}")
        return None
    if outcome != "COMPLETO" and not _text(doc.get("outcome_reason")):
        errors.append("outcome_reason: motivo richiesto per un esito non COMPLETO")
    if outcome in ("BLOCCATO_DA_DATI", "BLOCCATO_DA_FONTI") and has_data:
        errors.append("outcome: un esito BLOCCATO non è ammesso se esistono dati registrati (VERIFICATO, DICHIARATO, DA_CONFERMARE, IPOTESI): usare PARZIALE")
    if not has_data:
        want = "BLOCCATO_DA_FONTI" if blocked_src else "BLOCCATO_DA_DATI"
        if outcome != want:
            errors.append(f"outcome: senza dati registrati l'esito è {want}")
    return outcome


def _pending(doc, errors):
    pend = doc.get("pending_decisions", [])
    if not isinstance(pend, list) or not all(_text(p) for p in pend):
        errors.append("pending_decisions: elenco di testi (anche vuoto)")


def _run(argv, name, validate):
    if len(argv) != 2:
        print(f"uso: {name} <scheda.json>", file=sys.stderr)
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

EXTRA_FORBIDDEN = set()
EXTRA_TEXT_RES = []
EXTRA_TEXT_MSG = ""
CRITERIA = ("valore", "fattibilita", "costi", "rischi", "sostenibilita")
ALT_KINDS = {"non_intervenire", "concetto", "altro"}
ASSESS_STATUSES = SLOT_STATUSES


def validate(doc):
    errors = []
    if not isinstance(doc, dict):
        return ["radice: deve essere un oggetto"]
    _walk(doc, "$", errors)
    subject, scope = _context(doc.get("context"), errors)
    seen, flags = set(), {}

    exp_ids, _ = _activities(doc.get("experiments", []), "experiments", errors)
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
    alts = doc.get("alternatives")
    alt_open = False
    assess_st = []
    if not isinstance(alts, list):
        errors.append("alternatives: elenco richiesto, con l'alternativa non_intervenire")
        alts = []
    if not any(isinstance(a, dict) and a.get("kind") == "non_intervenire" for a in alts):
        errors.append("alternatives: manca l'alternativa non_intervenire")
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
        if not _text(a.get("description")):
            errors.append(f"{tag}.description: richiesta")
        _no_figures(tag, a, ("description",), errors)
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
            _no_figures(xt, x, ("note",), errors)
            assess_st.append(st)
            if any(e.get("examined") is False for e in vev):
                flags["unexamined"] = True
            frefs = _ids_list(xt, "figure_refs", x.get("figure_refs"), "fig", errors)
            _check_refs(xt, "figure_refs", frefs, fig_ids, errors)
            erefs = _ids_list(xt, "experiment_refs", x.get("experiment_refs"), "exp", errors,
                              required=st in ("IPOTESI", "DA_CONFERMARE"))
            _check_refs(xt, "experiment_refs", erefs, exp_ids, errors)

    gaps = doc.get("gaps")
    if not isinstance(gaps, list) or not all(_text(g) for g in gaps):
        errors.append("gaps: elenco di testi (anche vuoto)")
    _pending(doc, errors)

    # esito
    reg_needs = [s for s in need_st if s in REGISTRABLE]
    has_data = bool(reg_needs)
    blocked_src = any(s in ("NON_VERIFICABILE", "CONFLITTO_FONTI") for s in need_st)
    outcome = _basic_outcome(doc, errors, has_data, blocked_src)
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
        if any(s in ("DA_CONFERMARE", "CONFLITTO_FONTI", "NON_VERIFICABILE") for s in req_st):
            errors.append("outcome COMPLETO incompatibile con requisiti DA_CONFERMARE, NON_VERIFICABILE o CONFLITTO_FONTI")
        if flags.get("unexamined"):
            errors.append("outcome COMPLETO incompatibile con fonti non esaminate (evidenza examined false)")
    return errors


def main(argv):
    return _run(argv, "validate_concept.py", validate)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
