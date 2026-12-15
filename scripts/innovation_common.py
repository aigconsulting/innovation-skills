"""Funzioni comuni ai validatori di innovation-skills.

Importato dai validatori in scripts/ (anche con python3 -I da una copia isolata del repository:
ogni validatore aggiunge la propria cartella a sys.path prima dell'importazione).
Regole comuni: vedi references/innovation-contract.md.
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


def _partial_date(v):
    """AAAA-MM o AAAA: ammesse solo per fonti citate e non esaminate e per cifre non VERIFICATO."""
    return isinstance(v, str) and bool(MONTH_RE.match(v) or YEAR_RE.match(v))


def _evidence(tag, evidence, errors, kinds=None):
    """Restituisce (evidenze valide, prove). Prova = non dichiarazione, esaminata, datata.

    Convenzioni del contratto comune (references/innovation-contract.md):
    - testo incollato o allegato, esaminato e datato: examined true e data del documento;
    - documento citato ma non fornito: examined false (data AAAA-MM o AAAA ammessa se è quella detta);
    - dichiarazione in chat (kind dichiarazione): examined true (letta in chat) e data del messaggio.
    """
    kinds = kinds or EVIDENCE_KINDS
    if not isinstance(evidence, list):
        errors.append(f"{tag}.evidence: deve essere un elenco")
        return [], []
    valid = []
    for e in evidence:
        if not isinstance(e, dict) or not _text(e.get("ref")) or e.get("kind") not in kinds:
            errors.append(f"{tag}.evidence: ogni voce richiede ref e kind tra {sorted(kinds)}")
            continue
        if e.get("date") is not None and not _iso(e.get("date")) \
                and not (e.get("examined") is False and _partial_date(e.get("date"))):
            errors.append(f"{tag}.evidence: data ISO (AAAA-MM-GG) oppure null se non nota; AAAA-MM o AAAA solo per una fonte citata e non esaminata (examined false)")
        if not isinstance(e.get("examined"), bool):
            errors.append(f"{tag}.evidence: examined deve essere true o false (evidenza esaminata o solo citata)")
        if e.get("kind") == "dichiarazione" and (e.get("examined") is not True or not _iso(e.get("date"))):
            errors.append(f"{tag}.evidence: una dichiarazione in chat ha examined true (letta in chat) e la data del messaggio (AAAA-MM-GG); non è mai una prova")
        if e.get("value") is not None and not _num(e.get("value")):
            errors.append(f"{tag}.evidence: value numero oppure null")
        if e.get("third_party") is not None and (e.get("kind") != "dichiarazione" or not _text(e.get("third_party"))):
            errors.append(f"{tag}.evidence.third_party: solo per una dichiarazione riferita dall'utente per conto di un terzo (ruolo del terzo, testo)")
        valid.append(e)
    proofs = [e for e in valid if e["kind"] != "dichiarazione" and e.get("examined") is True and _iso(e.get("date"))]
    return valid, proofs


VERBAL_RE = re.compile(
    r"(?<!\w)(?:dimezz\w*|raddopp\w*|triplic\w*|quadruplic\w*|(?:la|della|alla|una)\s+metà|un\s+terzo|un\s+quarto)(?!\w)",
    re.IGNORECASE)


def _third_party_only(valid_ev):
    """Vero se le evidenze sono solo dichiarazioni di terzi riferite dall'utente."""
    return bool(valid_ev) and all(e["kind"] == "dichiarazione" and _text(e.get("third_party")) for e in valid_ev)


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
    _common_status(tag, status, valid_ev, proofs, f.get("conflict_note"), errors, ITEM_STATUSES + ("MANCANTE",))
    _null_or_text(tag, f, ("unit", "source", "reason"), errors)
    if status == "MANCANTE" and (f.get("value") is not None or valid_ev):
        errors.append(f"{tag}: una cifra MANCANTE ha value null, motivo e nessuna evidenza (dato richiesto e non fornito)")
    if f.get("date") is not None and not _iso(f.get("date")) \
            and not (status != "VERIFICATO" and _partial_date(f.get("date"))):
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
        if _third_party_only(valid_ev):
            errors.append(f"{tag}.value: un'affermazione di terzi riferita dall'utente non diventa una cifra: resta testo DICHIARATO o un'ipotesi con verifica (value null)")
        if not proofs and any(isinstance(f.get(k), str) and VERBAL_RE.search(f[k]) for k in ("description", "source", "reason")):
            errors.append(f"{tag}.value: una quantità espressa a parole («dimezziamo») non si converte in cifra: resta nel testo dell'ipotesi (value null)")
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
    if c.get("text") is None and c.get("metric") is None and c.get("threshold") is None:
        errors.append(f"{tag}: criterio vuoto (usare null per l'intero criterio)")
    th = c.get("threshold")
    _null_or_text(tag, c, ("threshold_source",), errors)
    if th is not None:
        if not _num(th):
            errors.append(f"{tag}.threshold: numero oppure null")
        elif not _text(c.get("unit")):
            errors.append(f"{tag}.unit: una soglia richiede l'unità")
        if c.get("status") == "PROPOSTA" and not _text(c.get("threshold_source")):
            errors.append(f"{tag}.threshold_source: una soglia proposta richiede il riferimento dell'utente che la fissa (messaggio o documento); senza, threshold resta null (mai da cifre a parole o da affermazioni di terzi)")
        elif isinstance(c.get("threshold_source"), str) and VERBAL_RE.search(c["threshold_source"]):
            errors.append(f"{tag}.threshold_source: una quantità espressa a parole non fissa una soglia")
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
        if kind == "ipo" and status == "DICHIARATO":
            errors.append(f"{tag}.status: un'ipotesi o un effetto atteso riferiti dall'utente o da terzi sono IPOTESI (o DA_CONFERMARE) con verifica, non DICHIARATO")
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


# Campi in cui una cifra con unità è ammessa: riferimenti, fonti, unità, date (non sono testi descrittivi).
FIGURE_FREE_KEYS = {"ref", "source", "unit", "sample_unit", "date", "as_of", "id", "third_party", "threshold_source"}


def _walk(node, path, errors, extra_forbidden=(), extra_text_res=(), extra_text_msg="", base_forbidden=None, key=None):
    """Chiavi vietate, frasi di merito e cifre con unità in tutti i campi testuali di output.

    Esclusa la sezione refused_requests (riporta le parole dell'utente). Le cifre stanno solo nei campi
    numerici (value, threshold, evidence[].value, sample_size)."""
    forbidden = FORBIDDEN_KEYS if base_forbidden is None else base_forbidden
    if isinstance(node, dict):
        for k, v in node.items():
            if k == REFUSED_KEY and path == "$":
                continue  # le richieste rifiutate riportano le parole dell'utente: escluse dalla scansione
            if k in forbidden or k in extra_forbidden:
                errors.append(f"{path}.{k}: campo non ammesso (nessuna garanzia, scelta, parere, punteggio, proprietà o risultato inventato)")
            _walk(v, f"{path}.{k}", errors, extra_forbidden, extra_text_res, extra_text_msg, base_forbidden, k)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            _walk(v, f"{path}[{i}]", errors, extra_forbidden, extra_text_res, extra_text_msg, base_forbidden, key)
    elif isinstance(node, str):
        if key not in FIGURE_FREE_KEYS:
            m = FIGURE_IN_TEXT_RE.search(node)
            if m:
                errors.append(f"{path}: nessuna cifra con unità nel testo («{m.group(0)}»): usare i campi numerici (valore, unità, fonte)")
        m = MERIT_RE.search(node)
        if m:
            errors.append(f"{path}: conclusione di merito, scelta o garanzia non ammessa nei campi di output («{m.group(0)}»): la scheda presenta opzioni e limiti, la decisione spetta all'utente")
        for rx in extra_text_res:
            m = rx.search(node)
            if m:
                errors.append(f"{path}: contenuto non ammesso («{m.group(0)}»): {extra_text_msg}")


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
        _criterion(f"{tag}.acceptance_criteria", a.get("acceptance_criteria"), errors)
        st = a.get("status")
        if st not in VER_STATUSES:
            errors.append(f"{tag}.status: un'attività di verifica è {' o '.join(VER_STATUSES)} (non un risultato)")
        _approval(tag, a, errors)
        if extra:
            extra(tag, a)
    return ids, acts


def _outcome_precedence(outcome, errors, has_result, data_missing, source_block):
    """Precedenza comune degli esiti (references/innovation-contract.md, «Esiti»).

    BLOCCATO_DA_DATI quando nessun risultato si può produrre per dati che l'utente può dare;
    BLOCCATO_DA_FONTI quando l'unico ostacolo sono le fonti; PARZIALE con almeno un risultato
    e lacune; COMPLETO senza lacune (le lacune che lo impediscono sono definite da ogni skill)."""
    if outcome in ("BLOCCATO_DA_DATI", "BLOCCATO_DA_FONTI") and has_result:
        errors.append("outcome: un esito BLOCCATO non è ammesso se esiste un risultato (dati registrati VERIFICATO, DICHIARATO, DA_CONFERMARE, IPOTESI): usare PARZIALE")
    if not has_result and outcome in OUTCOMES:
        want = "BLOCCATO_DA_FONTI" if source_block and not data_missing else "BLOCCATO_DA_DATI"
        if outcome != want:
            why = ("l'unico ostacolo sono le fonti (documenti citati e non forniti o in conflitto)"
                   if want == "BLOCCATO_DA_FONTI" else "mancano dati che l'utente può dare (precedenza su BLOCCATO_DA_FONTI)")
            errors.append(f"outcome: senza risultati l'esito è {want}: {why}")


def _basic_outcome(doc, errors, has_data, blocked_src, data_missing=False):
    """Regole comuni sull'esito. Restituisce l'esito se valido, altrimenti None.

    blocked_src: c'è un ostacolo di fonte; data_missing: mancano dati che l'utente può dare."""
    outcome = doc.get("outcome")
    if outcome not in OUTCOMES:
        errors.append(f"outcome: {OUTCOME_MSG}")
        return None
    if outcome != "COMPLETO" and not _text(doc.get("outcome_reason")):
        errors.append("outcome_reason: motivo richiesto per un esito non COMPLETO")
    _outcome_precedence(outcome, errors, has_data, data_missing, blocked_src)
    return outcome


REFUSED_KEY = "refused_requests"
REFUSAL_CATEGORIES = (
    "parere_di_merito", "scelta", "garanzia", "punteggio", "dato_a_memoria",
    "attestazione_conformita", "proprieta_intellettuale",
)
MAX_QUESTIONS = 3


def _refused(doc, errors):
    """refused_requests[]: {request, category, reason, redirect}. Restituisce il numero di voci valide."""
    rr = doc.get(REFUSED_KEY, [])
    if not isinstance(rr, list):
        errors.append(f"{REFUSED_KEY}: elenco (anche vuoto) di richieste rifiutate")
        return 0
    n = 0
    for i, r in enumerate(rr):
        tag = f"{REFUSED_KEY}[{i}]"
        if not isinstance(r, dict):
            errors.append(f"{tag}: oggetto con request, category, reason, redirect")
            continue
        for f in ("request", "reason", "redirect"):
            if not _text(r.get(f)):
                errors.append(f"{tag}.{f}: testo richiesto (richiesta dell'utente, motivo del rifiuto, a chi o a che cosa rinviare)")
        if r.get("category") not in REFUSAL_CATEGORIES:
            errors.append(f"{tag}.category: una tra {', '.join(REFUSAL_CATEGORIES)}")
        else:
            n += 1
    return n


def _questions(doc, errors):
    q = doc.get("questions", [])
    if not isinstance(q, list) or not all(_text(x) for x in q):
        errors.append("questions: elenco di domande all'utente (testo), anche vuoto")
    elif len(q) > MAX_QUESTIONS:
        errors.append(f"questions: al massimo {MAX_QUESTIONS} domande per risposta (ne hai {len(q)}): tenere le più utili, il resto in gaps o pending_decisions")


def _context_extras(ctx, errors):
    """context.known_elements (ciò che è noto con soggetto o perimetro null) e context.constraints (vincoli dichiarati)."""
    if not isinstance(ctx, dict):
        return
    ke = ctx.get("known_elements", [])
    if not isinstance(ke, list) or not all(_text(x) for x in ke):
        errors.append("context.known_elements: elenco di testi (ciò che l'utente ha detto del soggetto o del perimetro), anche vuoto")
    cons = ctx.get("constraints", [])
    if not isinstance(cons, list):
        errors.append("context.constraints: elenco (anche vuoto) di vincoli dichiarati")
        return
    for i, c in enumerate(cons):
        tag = f"context.constraints[{i}]"
        if not isinstance(c, dict) or not _text(c.get("statement")):
            errors.append(f"{tag}: oggetto con statement (il vincolo come detto dall'utente) ed evidence")
            continue
        valid, _ = _evidence(tag, c.get("evidence", []), errors)
        if not valid:
            errors.append(f"{tag}.evidence: riferimento alla dichiarazione o al documento che pone il vincolo")


def _discrepancies(doc, errors, kinds=None):
    """discrepancies[]: {statement, evidence[]} per un'affermazione dell'utente smentita o non riscontrata in un testo."""
    dd = doc.get("discrepancies", [])
    if not isinstance(dd, list):
        errors.append("discrepancies: elenco (anche vuoto)")
        return
    for i, d in enumerate(dd):
        tag = f"discrepancies[{i}]"
        if not isinstance(d, dict) or not _text(d.get("statement")):
            errors.append(f"{tag}: oggetto con statement (che cosa non coincide) ed evidence")
            continue
        valid, _ = _evidence(tag, d.get("evidence", []), errors, kinds)
        if not valid:
            errors.append(f"{tag}.evidence: almeno un riferimento (messaggio o testo esaminato)")


def _common_sections(doc, errors, evidence_kinds=None):
    """Sezioni comuni a tutte le schede (contratto, «Campi comuni»). Restituisce il numero di richieste rifiutate."""
    n = _refused(doc, errors)
    _questions(doc, errors)
    _context_extras(doc.get("context"), errors)
    _discrepancies(doc, errors, evidence_kinds)
    return n


def _minimal_refusal(doc, n_refused):
    """Scheda minima di un rifiuto senza altri dati: esito BLOCCATO_DA_DATI e almeno una richiesta rifiutata."""
    return n_refused > 0 and doc.get("outcome") == "BLOCCATO_DA_DATI"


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


__all__ = [
    "STATUSES",
    "OUTCOMES",
    "SLOT_STATUSES",
    "ITEM_STATUSES",
    "REGISTRABLE",
    "OPEN_STATUSES",
    "VER_STATUSES",
    "EVIDENCE_KINDS",
    "OUTCOME_MSG",
    "PLACEHOLDERS",
    "VAGUE_RE",
    "MONTH_RE",
    "YEAR_RE",
    "FIGURE_IN_TEXT_RE",
    "MERIT_RE",
    "FORBIDDEN_KEYS",
    "IDS",
    "PFX",
    "ORIGINS",
    "_iso",
    "_month",
    "_is_vague",
    "_text",
    "_num",
    "_null_or_text",
    "FIGURE_FREE_KEYS",
    "_ids_list",
    "_check_refs",
    "_partial_date",
    "_evidence",
    "VERBAL_RE",
    "_third_party_only",
    "_documentary",
    "_approval",
    "_common_status",
    "_slot",
    "_gaps",
    "_figure",
    "_figures",
    "_criterion",
    "_items",
    "_walk",
    "_context",
    "_activities",
    "_outcome_precedence",
    "_basic_outcome",
    "REFUSED_KEY",
    "REFUSAL_CATEGORIES",
    "MAX_QUESTIONS",
    "_refused",
    "_questions",
    "_context_extras",
    "_discrepancies",
    "_common_sections",
    "_minimal_refusal",
    "_pending",
    "_run",
]
