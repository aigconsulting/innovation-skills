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
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from innovation_common import *  # noqa: E402,F401,F403  (modulo comune: references/innovation-contract.md)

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


def _maturity(mat, errors):
    """Maturità in TS (tema 7): la skill non assegna livelli.

    - livello (level_label) solo con scala (oggetto name, version, source) e stato VERIFICATO o DICHIARATO;
    - un livello riportato da un documento o dall'utente è DICHIARATO; VERIFICATO solo con scala completa
      (nome, versione, fonte) e readiness_ref, il riferimento a una scheda innovation-technology-readiness
      che ha assegnato il livello;
    - senza scala, uno stadio riferito («prototipo») va in declared_stage con stato DICHIARATO e level_label
      e scale null; MANCANTE solo senza alcuna informazione."""
    tag = "technology.maturity"
    status = mat.get("status")
    valid_ev, proofs = _evidence(tag, mat.get("evidence", []), errors)
    _common_status(tag, status, valid_ev, proofs, mat.get("conflict_note"), errors, SLOT_STATUSES)
    _null_or_text(tag, mat, ("level_label", "declared_stage", "reason", "readiness_ref"), errors)
    level, stage = mat.get("level_label"), mat.get("declared_stage")
    if "scale" in mat:
        errors.append(f"{tag}.scale: sostituito da scale_name, scale_version, scale_source (testo o null)")
    _null_or_text(tag, mat, ("scale_name", "scale_version", "scale_source"), errors)
    has_scale = _text(mat.get("scale_name"))
    scale_ok = all(_text(mat.get(f)) for f in ("scale_name", "scale_version", "scale_source"))
    if level is not None:
        if not has_scale:
            errors.append(f"{tag}.scale_name: un livello di maturità richiede la scala (almeno il nome; nome, versione e fonte per VERIFICATO)")
        if status not in ("VERIFICATO", "DICHIARATO"):
            errors.append(f"{tag}.level_label: un livello solo con stato VERIFICATO (scheda di innovation-technology-readiness) o DICHIARATO (riportato da un documento o dall'utente)")
    elif any(mat.get(f) is not None for f in ("scale_name", "scale_version", "scale_source")):
        errors.append(f"{tag}.scale_name: senza livello la scala è null")
    if status == "VERIFICATO":
        if level is None or not scale_ok or not _text(mat.get("readiness_ref")):
            errors.append(f"{tag}: VERIFICATO solo con livello, scala completa (nome, versione, fonte) e readiness_ref verso una scheda innovation-technology-readiness che ha assegnato il livello; un livello riportato da un documento è DICHIARATO")
    elif mat.get("readiness_ref") is not None and status != "DICHIARATO":
        errors.append(f"{tag}.readiness_ref: ammesso con VERIFICATO o DICHIARATO")
    if status in ("DICHIARATO", "DA_CONFERMARE", "IPOTESI") and level is None and not _text(stage):
        errors.append(f"{tag}: con stato {status} serve il livello (con la scala) oppure lo stadio riferito in declared_stage")
    if status == "MANCANTE" and (stage is not None or level is not None or valid_ev):
        errors.append(f"{tag}: MANCANTE solo senza alcuna informazione (con uno stadio riferito: DICHIARATO con declared_stage)")
    if status in ("MANCANTE", "NON_VERIFICABILE", "NON_APPLICABILE", "CONFLITTO_FONTI", "DA_CONFERMARE", "IPOTESI") \
            and not _text(mat.get("reason")):
        errors.append(f"{tag}.reason: motivo richiesto con stato {status}")
    if status in ("NON_VERIFICABILE", "NON_APPLICABILE") and not valid_ev:
        errors.append(f"{tag}: {status} richiede il riferimento (documento citato o dichiarazione)")
    return status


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
    _walk(doc, "$", errors, EXTRA_FORBIDDEN, EXTRA_TEXT_RES, EXTRA_TEXT_MSG)
    n_refused = _common_sections(doc, errors)
    minimal = _minimal_refusal(doc, n_refused)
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
    if tech is None and minimal:
        tech = {}  # scheda minima di un rifiuto: nessuna tecnologia fittizia
    elif not isinstance(tech, dict):
        errors.append("technology: oggetto richiesto (anche con stato MANCANTE)")
        tech = {}
    else:
        tech_st, tev, _ = _slot("technology", tech, "description", errors, SLOT_STATUSES)
        _gaps("technology", tech, tech_st, errors)
        if any(e.get("examined") is False for e in tev):
            flags["unexamined"] = True
    mat = tech.get("maturity")
    mat_st = None
    if mat is not None:
        if not isinstance(mat, dict):
            errors.append("technology.maturity: oggetto oppure null se non fornita")
        else:
            mat_st = _maturity(mat, errors)
            if any(isinstance(e, dict) and e.get("examined") is False for e in mat.get("evidence") or []):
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
    pre_st = []
    if opts is None and minimal:
        opts = []
    if not isinstance(opts, list):
        errors.append("options: elenco richiesto con le cinque modalità " + ", ".join(MODES))
        opts = []
    modes = [o.get("mode") for o in opts if isinstance(o, dict)]
    for m in (MODES if not (minimal and not opts) else ()):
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
        _items(o.get("prerequisites", []), f"{mode}.prerequisites", "pre", seen, errors, pre_st, ver_ids=ver_ids, flags=flags)
        _items(o.get("hypotheses", []), f"{mode}.hypotheses", "ipo", seen, errors, [], ver_ids=ver_ids, flags=flags)
        if st == "MANCANTE":
            for k in ("prerequisites", "hypotheses", "risks"):
                for x in o.get(k, []) if isinstance(o.get(k), list) else []:
                    if isinstance(x, dict) and x.get("origin") == "ipotesi_analisi":
                        errors.append(f"{mode}.{k}: con la modalità MANCANTE solo reason, gaps e sources_to_consult; nessuna voce dell'analisi ({x.get('id')})")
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

    ipr = doc.get("ip_referral", [])
    if not isinstance(ipr, list) or not all(_text(x) for x in ipr):
        errors.append("ip_referral: elenco di questioni da rinviare a intellectual-property-skills (anche vuoto)")
        ipr = []
    for m in ("licenza", "collaborazione"):
        if opt_st.get(m) not in (None, "NON_APPLICABILE", "MANCANTE") and not ipr:
            errors.append(f"ip_referral: con {m} applicabile elencare le questioni di proprietà intellettuale da rinviare a intellectual-property-skills (senza valutarle)")
    if not isinstance(doc.get("gaps", []), list) or not all(_text(g) for g in doc.get("gaps", [])):
        errors.append("gaps: elenco di testi (anche vuoto)")
    _pending(doc, errors)

    # esito: precedenza comune; risultato = un dato registrato su tecnologia, maturità, fabbisogni o modalità
    core_st = ([tech_st] if tech_st else []) + ([mat_st] if mat_st else []) + need_st
    all_st = core_st + list(opt_st.values())
    has_data = any(s in REGISTRABLE for s in all_st)
    blocked_src = any(s in ("NON_VERIFICABILE", "CONFLITTO_FONTI") for s in core_st)
    data_missing = tech_st in (None, "MANCANTE") or not need_st
    outcome = _basic_outcome(doc, errors, has_data, blocked_src, data_missing)
    if not has_data and (doc.get("partner_profiles") or acts or ipo_ids or pre_ids):
        errors.append("outcome: senza dati registrati non si propongono profili di partner, ipotesi, prerequisiti o verifiche")
    if outcome == "COMPLETO":
        if scope is None:
            errors.append("outcome COMPLETO incompatibile con perimetro ignoto (context.scope null)")
        if subject is None:
            errors.append("outcome COMPLETO incompatibile con soggetto ignoto (context.subject null)")
        if tech_st != "VERIFICATO":
            errors.append("outcome COMPLETO richiede la tecnologia VERIFICATO (descrizione da un testo esaminato e datato: i fatti richiedono VERIFICATO)")
        if mat_st not in ("VERIFICATO", "DICHIARATO") or not isinstance(mat, dict) or mat.get("level_label") is None \
                or not _text(mat.get("scale_name")):
            errors.append("outcome COMPLETO incompatibile con maturità assente o senza livello VERIFICATO/DICHIARATO")
        if not need_st or any(s not in ("VERIFICATO", "DICHIARATO") for s in need_st):
            errors.append("outcome COMPLETO incompatibile con fabbisogni assenti o non VERIFICATO/DICHIARATO")
        for m, s in opt_st.items():
            if s not in ("VERIFICATO", "DICHIARATO", "IPOTESI", "NON_APPLICABILE"):
                errors.append(f"outcome COMPLETO incompatibile con la modalità {m} in stato {s} (serve VERIFICATO, DICHIARATO, IPOTESI con verifica proposta o NON_APPLICABILE con riferimento)")
        if any(s in OPEN_STATUSES for s in fig_st) or flags.get("null_value"):
            errors.append("outcome COMPLETO incompatibile con cifre essenziali null o non confermate")
        if any(s != "VERIFICATO" for s in fig_st):
            errors.append("outcome COMPLETO richiede cifre VERIFICATO (i fatti richiedono una fonte esaminata e datata)")
        if any(s in OPEN_STATUSES for s in pre_st):
            errors.append("outcome COMPLETO incompatibile con prerequisiti MANCANTE, DA_CONFERMARE, NON_VERIFICABILE o CONFLITTO_FONTI (ammessi IPOTESI con verifica proposta)")
        if doc.get("gaps"):
            errors.append("outcome COMPLETO incompatibile con lacune aperte (gaps non vuoto)")
        if any(s in OPEN_STATUSES for s in risk_st):
            errors.append("outcome COMPLETO incompatibile con rischi MANCANTE, DA_CONFERMARE, NON_VERIFICABILE o CONFLITTO_FONTI")
        if flags.get("unexamined"):
            errors.append("outcome COMPLETO incompatibile con fonti non esaminate (evidenza examined false)")
    return errors


def main(argv):
    return _run(argv, "validate_transfer.py", validate)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
