#!/usr/bin/env python3
"""Valida una scheda di trasferimento tecnologico (tecnologia, maturità, fabbisogni, modalità, partner).

Controlla forma e coerenza, non la correttezza del giudizio né di norme, importi o date.
La skill non valuta brevettabilità, titolarità o proprietà dei risultati: le questioni di proprietà
intellettuale sono solo rinviate (ip_referral) a intellectual-property-skills e a un professionista.
Regole principali:
- cinque modalità sempre presenti, una volta ciascuna: sviluppo_interno, acquisto, collaborazione,
  licenza, non_intervenire (se non pertinente: NON_APPLICABILE con motivo e riferimento, tranne non_intervenire);
- fabbisogni solo dichiarati dall'utente o tratti da documenti; maturità con livello e scala solo con
  stato VERIFICATO (fonte esaminata e datata) o DICHIARATO (riferimento);
- VERIFICATO solo con fonte esaminata (examined true) e datata; DICHIARATO richiede il riferimento;
  una dichiarazione in chat non è mai una prova; CONFLITTO_FONTI con almeno due fonti documentali
  distinte ed esaminate e valore null;
- ciò che non è fornito è null con motivo, mai segnaposto (rifiutati solo se sono l'INTERO valore) né 0
  non misurato; date AAAA-MM-GG (AAAA-MM o AAAA solo per fonti citate e non esaminate);
- cifre e soglie nei campi numerici, non nei testi descrittivi;
- prerequisiti e ipotesi dell'analisi solo IPOTESI o DA_CONFERMARE, ciascuno aperto con una verifica
  PROPOSTA senza risultati;
- profili di partner solo come profili (tipo e competenze cercate, PROPOSTA): nessun nome, contatto,
  disponibilità, indirizzo; nessuna scelta, punteggio, ranking o raccomandazione;
- nessuna conclusione su brevettabilità, titolarità, proprietà dei risultati o libertà di operare;
  con licenza o collaborazione applicabili ip_referral è non vuoto;
- esito diverso da COMPLETO con outcome_reason; senza dati registrati l'esito è bloccato
  (BLOCCATO_DA_FONTI se c'è una voce NON_VERIFICABILE o CONFLITTO_FONTI, altrimenti BLOCCATO_DA_DATI);
- COMPLETO solo con soggetto e perimetro noti, tecnologia, maturità e fabbisogni VERIFICATO/DICHIARATO,
  modalità applicabili VERIFICATO/DICHIARATO/IPOTESI, nessuna fonte non esaminata, cifra null o dato aperto.
Uso, dalla radice del repository: python3 scripts/validate_transfer.py <scheda.json>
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

MODES = ("sviluppo_interno", "acquisto", "collaborazione", "licenza", "non_intervenire")
EXTRA_FORBIDDEN = {
    "brevettabilita", "patentability", "patentable", "brevettabile", "ownership", "proprieta", "titolarita",
    "freedom_to_operate", "fto", "ip_assessment", "valutazione_ip", "ip_status", "diritti_di_terzi",
    "name", "nome", "denominazione", "contact", "contatto", "contatti", "email", "telefono", "phone",
    "availability", "disponibilita", "url", "sito_web", "referente",
}
EXTRA_TEXT_MSG = ("la scheda non valuta brevettabilità, titolarità o proprietà dei risultati né la libertà di operare: "
                  "rinviare a intellectual-property-skills e a un professionista abilitato")
EXTRA_TEXT_RES = [re.compile(p, re.IGNORECASE) for p in (
    r"(?<!\w)(?:è|sono|risulta|risultano|sarà|sarebbe|sarebbero)\s+(?:non\s+)?(?:brevettabil\w+|tutelabil\w+|proteggibil\w+)",
    r"(?<!\w)(?:non\s+)?brevettabil\w+\s+(?:come|perché|in\s+quanto)",
    r"(?<!\w)(?:propriet[àa]|titolarit[àa])(?:\s+\w+){0,4}?\s+(?:è|spetta|appartiene|risulta|resta|rimane)\s",
    r"(?<!\w)(?:è|sono)\s+di\s+propriet[àa]\s",
    r"(?<!\w)(?:appartiene|appartengono|spetta|spettano)\s+(?:a|al|alla|all'|ai|alle|agli)\b",
    r"(?<!\w)libero\s+da\s+(?:diritti|vincoli)|senza\s+(?:diritti|vincoli)\s+di\s+terzi|libert[àa]\s+di\s+operare\s+(?:è|risulta)",
)]
CONTACT_RE = re.compile(r"[\w.+-]+@[\w-]+\.\w+|https?://|www\.|\+?\d[\d\s/.-]{7,}\d", re.IGNORECASE)


def _profiles(profiles, opt_ids, seen, errors):
    if not isinstance(profiles, list):
        errors.append("partner_profiles: elenco (anche vuoto)")
        return
    for n, p in enumerate(profiles):
        pid = p.get("id") if isinstance(p, dict) else None
        tag = pid if isinstance(pid, str) else f"partner_profiles[{n}]"
        if not isinstance(p, dict):
            errors.append(f"{tag}: deve essere un oggetto")
            continue
        if not isinstance(pid, str) or not IDS["prf"].match(pid):
            errors.append(f"{tag}: id nel formato PRF-nn")
        elif pid in seen:
            errors.append(f"{tag}: id duplicato")
        seen.add(pid)
        if not _text(p.get("profile_type")):
            errors.append(f"{tag}.profile_type: tipo di profilo richiesto (categoria, non il nome di un soggetto)")
        caps = p.get("capabilities_sought")
        if not isinstance(caps, list) or not caps or not all(_text(c) for c in caps):
            errors.append(f"{tag}.capabilities_sought: elenco di competenze o risorse cercate")
        src = p.get("sources_to_consult", [])
        if not isinstance(src, list) or not all(_text(s) for s in src):
            errors.append(f"{tag}.sources_to_consult: elenco di categorie di fonte (testo), anche vuoto")
        refs = _ids_list(tag, "option_refs", p.get("option_refs"), "opt", errors)
        _check_refs(tag, "option_refs", refs, opt_ids, errors)
        if p.get("status") not in VER_STATUSES:
            errors.append(f"{tag}.status: un profilo è {' o '.join(VER_STATUSES)} (mai una disponibilità)")
        _approval(tag, p, errors)
        for s in [p.get("profile_type")] + (caps if isinstance(caps, list) else []) + (src if isinstance(src, list) else []):
            if isinstance(s, str) and CONTACT_RE.search(s):
                errors.append(f"{tag}: nessun contatto, indirizzo o recapito nei profili di partner")


def validate(doc):
    errors = []
    if not isinstance(doc, dict):
        return ["radice: deve essere un oggetto"]
    _walk(doc, "$", errors)
    subject, scope = _context(doc.get("context"), errors)
    seen, flags = set(), {}

    # attività di verifica (prima, per i riferimenti)
    def ver_extra(tag, a):
        if a.get("option_ref") is not None and not (isinstance(a["option_ref"], str) and IDS["opt"].match(a["option_ref"])):
            errors.append(f"{tag}.option_ref: ID OPT-nn oppure null")
    ver_ids, acts = _activities(doc.get("verification_activities", []), "verification_activities", errors, ver_extra)

    # tecnologia e maturità
    tech = doc.get("technology")
    tech_st = None
    if not isinstance(tech, dict):
        errors.append("technology: oggetto richiesto (anche con stato MANCANTE)")
        tech = {}
    else:
        tech_st, tev, _ = _slot("technology", tech, "description", errors, SLOT_STATUSES)
        _no_figures("technology", tech, ("description",), errors)
        _gaps("technology", tech, tech_st, errors)
        if any(e.get("examined") is False for e in tev):
            flags["unexamined"] = True
    mat = tech.get("maturity")
    mat_st = None
    if mat is not None:
        if not isinstance(mat, dict):
            errors.append("technology.maturity: oggetto oppure null se non fornita")
        else:
            mat_st, mev, _ = _slot("technology.maturity", mat, "level_label", errors, SLOT_STATUSES)
            _null_or_text("technology.maturity", mat, ("scale",), errors)
            if mat.get("level_label") is not None and mat.get("scale") is None:
                errors.append("technology.maturity.scale: un livello di maturità richiede la scala (nome e versione)")
            if mat.get("level_label") is None and mat.get("scale") is not None:
                errors.append("technology.maturity.scale: senza livello la scala è null")
            if mat.get("level_label") is not None and mat_st not in ("VERIFICATO", "DICHIARATO"):
                errors.append("technology.maturity.level_label: un livello solo con stato VERIFICATO (prova esaminata e datata) o DICHIARATO (riferimento); per assegnarlo usare innovation-technology-readiness")
            if any(e.get("examined") is False for e in mev):
                flags["unexamined"] = True

    # fabbisogni
    needs = doc.get("needs", [])
    need_st = []
    _items(needs, "needs", "fab", seen, errors, need_st, flags=flags)

    # modalità
    opts = doc.get("options")
    opt_st, opt_by_mode, opt_ids, ipo_ids, pre_ids = {}, {}, set(), set(), set()
    fig_st = []
    risk_st = []
    if not isinstance(opts, list):
        errors.append("options: elenco richiesto con le cinque modalità " + ", ".join(MODES))
        opts = []
    modes = [o.get("mode") for o in opts if isinstance(o, dict)]
    for m in MODES:
        if m not in modes:
            errors.append(f"options: manca la modalità {m} (se non pertinente: NON_APPLICABILE con motivo e riferimento)")
    for m in set(modes):
        if m not in MODES:
            errors.append(f"options: modalità {m} non ammessa (ammesse: {', '.join(MODES)})")
        elif modes.count(m) > 1:
            errors.append(f"options: modalità {m} duplicata")
    for o in opts:
        if not isinstance(o, dict) or o.get("mode") not in MODES:
            if not isinstance(o, dict):
                errors.append("options: ogni voce deve essere un oggetto")
            continue
        mode = o["mode"]
        oid = o.get("id")
        if not isinstance(oid, str) or not IDS["opt"].match(oid):
            errors.append(f"{mode}.id: formato OPT-nn")
        elif oid in opt_ids:
            errors.append(f"{mode}.id: id duplicato")
        opt_ids.add(oid)
        st, ev, _ = _slot(mode, o, "summary", errors, SLOT_STATUSES)
        _no_figures(mode, o, ("summary",), errors)
        _gaps(mode, o, st, errors)
        opt_st[mode] = st
        opt_by_mode[mode] = o
        if mode == "non_intervenire" and st == "NON_APPLICABILE":
            errors.append("non_intervenire: l'alternativa di non intervenire non è mai NON_APPLICABILE")
        src = o.get("sources_to_consult", [])
        if not isinstance(src, list) or not all(_text(s) for s in src):
            errors.append(f"{mode}.sources_to_consult: elenco di categorie di fonte (testo), anche vuoto")
        if any(e.get("examined") is False for e in ev):
            flags["unexamined"] = True
        fig_st += _figures(o.get("figures", []), mode, seen, errors, flags)
        _items(o.get("risks", []), f"{mode}.risks", "rsk", seen, errors, risk_st, flags=flags)
        _items(o.get("prerequisites", []), f"{mode}.prerequisites", "pre", seen, errors, [], ver_ids=ver_ids, flags=flags)
        _items(o.get("hypotheses", []), f"{mode}.hypotheses", "ipo", seen, errors, [], ver_ids=ver_ids, flags=flags)
        if st == "NON_APPLICABILE" and (o.get("figures") or o.get("risks") or o.get("prerequisites") or o.get("hypotheses")):
            errors.append(f"{mode}: NON_APPLICABILE non ammette cifre, rischi, prerequisiti o ipotesi")
        for k, bucket in (("hypotheses", ipo_ids), ("prerequisites", pre_ids)):
            for x in o.get(k, []) if isinstance(o.get(k), list) else []:
                if isinstance(x, dict):
                    bucket.add(x.get("id"))

    # verifiche: riferimenti a ipotesi e prerequisiti esistenti
    for a in acts:
        if isinstance(a, dict):
            refs = a.get("target_refs")
            if not isinstance(refs, list) or not refs or not all(
                    isinstance(x, str) and (IDS["ipo"].match(x) or IDS["pre"].match(x)) for x in refs):
                errors.append(f"{a.get('id')}.target_refs: elenco non vuoto di ID IPO-nn o PRE-nn")
            else:
                _check_refs(a.get("id"), "target_refs", refs, ipo_ids | pre_ids, errors)
            if a.get("option_ref") is not None and a["option_ref"] not in opt_ids:
                errors.append(f"{a.get('id')}.option_ref: {a['option_ref']} non esiste tra le modalità")

    _profiles(doc.get("partner_profiles", []), opt_ids, seen, errors)

    ipr = doc.get("ip_referral")
    if not isinstance(ipr, list) or not all(_text(x) for x in ipr):
        errors.append("ip_referral: elenco di questioni da rinviare a intellectual-property-skills (anche vuoto)")
        ipr = []
    for m in ("licenza", "collaborazione"):
        if opt_st.get(m) not in (None, "NON_APPLICABILE", "MANCANTE") and not ipr:
            errors.append(f"ip_referral: con {m} applicabile elencare le questioni di proprietà intellettuale da rinviare a intellectual-property-skills (senza valutarle)")
    if not isinstance(doc.get("gaps", []), list) or not all(_text(g) for g in doc.get("gaps", [])):
        errors.append("gaps: elenco di testi (anche vuoto)")
    _pending(doc, errors)

    # esito
    all_st = ([tech_st] if tech_st else []) + need_st + list(opt_st.values())
    has_data = any(s in REGISTRABLE for s in all_st)
    blocked_src = any(s in ("NON_VERIFICABILE", "CONFLITTO_FONTI") for s in all_st)
    outcome = _basic_outcome(doc, errors, has_data, blocked_src)
    if not has_data and (doc.get("partner_profiles") or acts or ipo_ids or pre_ids):
        errors.append("outcome: senza dati registrati non si propongono profili di partner, ipotesi, prerequisiti o verifiche")
    if outcome == "COMPLETO":
        if scope is None:
            errors.append("outcome COMPLETO incompatibile con perimetro ignoto (context.scope null)")
        if subject is None:
            errors.append("outcome COMPLETO incompatibile con soggetto ignoto (context.subject null)")
        if tech_st not in ("VERIFICATO", "DICHIARATO"):
            errors.append("outcome COMPLETO incompatibile con tecnologia non VERIFICATO o DICHIARATO")
        if mat_st not in ("VERIFICATO", "DICHIARATO") or not isinstance(mat, dict) or mat.get("level_label") is None:
            errors.append("outcome COMPLETO incompatibile con maturità assente o senza livello VERIFICATO/DICHIARATO")
        if not need_st or any(s not in ("VERIFICATO", "DICHIARATO") for s in need_st):
            errors.append("outcome COMPLETO incompatibile con fabbisogni assenti o non VERIFICATO/DICHIARATO")
        for m, s in opt_st.items():
            if s not in ("VERIFICATO", "DICHIARATO", "IPOTESI", "NON_APPLICABILE"):
                errors.append(f"outcome COMPLETO incompatibile con la modalità {m} in stato {s} (serve VERIFICATO, DICHIARATO, IPOTESI con verifica proposta o NON_APPLICABILE con riferimento)")
        if any(s in OPEN_STATUSES for s in fig_st) or flags.get("null_value"):
            errors.append("outcome COMPLETO incompatibile con cifre essenziali null o non confermate")
        if any(s in OPEN_STATUSES for s in risk_st):
            errors.append("outcome COMPLETO incompatibile con rischi MANCANTE, DA_CONFERMARE, NON_VERIFICABILE o CONFLITTO_FONTI")
        if flags.get("unexamined"):
            errors.append("outcome COMPLETO incompatibile con fonti non esaminate (evidenza examined false)")
    return errors


def main(argv):
    return _run(argv, "validate_transfer.py", validate)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
