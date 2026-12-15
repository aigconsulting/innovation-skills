#!/usr/bin/env python3
"""Valida una scheda di maturità tecnologica (TRL) e industrializzabilità.

Controlla forma e coerenza, non la correttezza del giudizio tecnico.
Regole: un livello TRL solo con prova esaminata e scala dichiarata (nome, versione, fonte),
descrittori dei livelli inferiori soddisfatti (una prova esaminata per ogni livello da 1 a N),
TRL solo sulla dimensione tecnologica, livello dichiarato senza prova registrato a parte
(declared_trl), livello attribuito a una prova dall'utente in claimed_levels (non in levels),
campi non forniti null (anche la tecnologia, con esito non COMPLETO), prova esaminata con livello
non assegnabile DA_CONFERMARE, CONFLITTO_FONTI con almeno due prove esaminate e conflict_note,
nessuna equivalenza TRL = prontezza commerciale, nessuna attestazione di conformità, esito coerente
con la precedenza comune (references/innovation-contract.md).
Uso, dalla radice del repository: python3 scripts/validate_readiness.py <scheda.json>
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from innovation_common import *  # noqa: E402,F401,F403  (modulo comune: references/innovation-contract.md)

DIMENSIONS = {"tecnologica", "produttiva", "commerciale", "normativa"}
TR_EVIDENCE_KINDS = {"prova", "documento", "dichiarazione"}
TR_FORBIDDEN = {
    "pronto_mercato", "market_ready", "prontezza_commerciale_da_trl",
    "conforme_iso", "iso_conformity", "conformita_certificata",
}
TR_TEXT_MSG = "il TRL non equivale alla prontezza commerciale e la scheda non attesta conformità (ISO 56000 o altre)"
TR_TEXT_RES = [re.compile(p, re.IGNORECASE) for p in (
    r"(?<!\w)(?:è|sono|risulta|risultano)\s+(?:quindi\s+)?pront[oaie]\s+per\s+il\s+mercato",
    r"(?<!\w)(?:è|sono|risulta|risultano)\s+conform[ie]\s+(?:a|alla|alle|allo)\s",
    r"(?<!\w)(?:si\s+)?certific(?:a|hiamo|ato|ata)\s+(?:la\s+)?conformit[àa]",
)]
ID_RE = re.compile(r"^[A-Z]{2,5}-\d{2,}$")
LEVEL_STATUSES = ("VERIFICATO", "DICHIARATO", "DA_CONFERMARE", "IPOTESI")
OPEN = ("MANCANTE", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI", "IPOTESI", "DICHIARATO")


def _int_levels(v):
    return isinstance(v, list) and all(isinstance(x, int) and not isinstance(x, bool) and 1 <= x <= 9 for x in v)


def _tr_evidence(tag, evidence, scale_ok, errors):
    """Evidenze TR: comuni più descrittore, livelli, campione e ambiente di prova.

    Restituisce (valide, prove con descrittore, prove esaminate e datate)."""
    valid, examined = _evidence(tag, evidence, errors, TR_EVIDENCE_KINDS)
    proofs = []
    for e in valid:
        if e.get("descriptor") is not None and not _text(e.get("descriptor")):
            errors.append(f"{tag}.evidence.descriptor: testo oppure null")
        for f in ("levels", "claimed_levels"):
            if e.get(f) is not None and not _int_levels(e.get(f)):
                errors.append(f"{tag}.evidence.{f}: elenco di interi 1-9 oppure assente")
        if e.get("levels") and not scale_ok:
            errors.append(f"{tag}.evidence.levels: i livelli coperti da una prova si indicano solo con la scala dichiarata (nome, versione, fonte); il livello attribuito dall'utente va in claimed_levels")
        if e.get("levels") and e.get("kind") != "prova":
            errors.append(f"{tag}.evidence.levels: solo una prova copre livelli")
        size = e.get("sample_size")
        if size is not None:
            if not _num(size) or size <= 0:
                errors.append(f"{tag}.evidence.sample_size: numero positivo oppure null")
            elif not _text(e.get("sample_unit")):
                errors.append(f"{tag}.evidence.sample_unit: un campione richiede l'unità (es. «campioni»)")
            if e.get("examined") is not True or e.get("kind") == "dichiarazione":
                errors.append(f"{tag}.evidence.sample_size: solo da una prova o un documento esaminati")
        _null_or_text(f"{tag}.evidence", e, ("sample_unit", "test_environment"), errors)
        if e.get("kind") == "prova" and e.get("examined") is True and _text(e.get("descriptor")):
            proofs.append(e)
    return valid, proofs, examined


def validate(doc):
    errors = []
    if not isinstance(doc, dict):
        return ["radice: deve essere un oggetto"]
    _walk(doc, "$", errors, TR_FORBIDDEN, TR_TEXT_RES, TR_TEXT_MSG)

    ctx = doc.get("context")
    if not isinstance(ctx, dict):
        errors.append("context: mancante")
        ctx = {}
    tech = ctx.get("technology")
    if tech is not None and not _text(tech):
        errors.append("context.technology: testo oppure null se non fornita (non un segnaposto)")
    env = ctx.get("environment_of_use")
    if env is not None and not _text(env):
        errors.append("context.environment_of_use: testo oppure null se non fornito (non un segnaposto)")
    items = doc.get("assessments")
    any_level = isinstance(items, list) and any(isinstance(i, dict) and i.get("trl") is not None for i in items)
    if env is None and any_level:
        errors.append("context.environment_of_use: richiesto se è assegnato un livello")
    if tech is None and any_level:
        errors.append("context.technology: richiesta se è assegnato un livello")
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
        errors.append(f"outcome: uno tra {', '.join(OUTCOMES)}")
        outcome = None
    elif outcome != "COMPLETO" and not _text(doc.get("outcome_reason")):
        errors.append("outcome_reason: motivo richiesto per un esito non COMPLETO")

    if not isinstance(items, list):
        errors.append("assessments: elenco richiesto (vuoto solo con esito bloccato)")
        items = []
    if not items and outcome not in ("BLOCCATO_DA_DATI", "BLOCCATO_DA_FONTI"):
        errors.append("assessments: elenco non vuoto richiesto, salvo esito BLOCCATO_DA_DATI o BLOCCATO_DA_FONTI")

    seen = set()
    results, source_block, statuses, tech_verified = 0, False, [], False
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
        statuses.append(status)
        _null_or_text(tag, it, ("reason", "conflict_note"), errors)

        evidence = it.get("evidence") if it.get("evidence") is not None else []
        valid, proofs, examined = _tr_evidence(tag, evidence, scale_ok, errors)
        docs = [e for e in valid if e["kind"] != "dichiarazione"]
        cited = [e for e in docs if e.get("examined") is False]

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
                if status == "VERIFICATO" and any(not _iso(e.get("date")) for e in proofs):
                    errors.append(f"{tag}: VERIFICATO richiede la data della prova")
                if status not in LEVEL_STATUSES:
                    errors.append(f"{tag}.status: con un livello assegnato usare VERIFICATO, DICHIARATO, DA_CONFERMARE o IPOTESI")
                if status == "VERIFICATO" and not proofs:
                    errors.append(f"{tag}: VERIFICATO senza prova")
                results += 1
                if status == "VERIFICATO" and dim == "tecnologica":
                    tech_verified = True
        else:
            if status == "VERIFICATO":
                errors.append(f"{tag}: VERIFICATO senza livello assegnato")
            if not _text(it.get("reason")):
                errors.append(f"{tag}.reason: motivo richiesto quando il livello è null")
            if status == "MANCANTE" and docs:
                errors.append(f"{tag}: MANCANTE non ammette prove o documenti (esaminati: DA_CONFERMARE; solo citati: NON_VERIFICABILE)")
            if examined and status not in ("DA_CONFERMARE", "CONFLITTO_FONTI", "NON_APPLICABILE"):
                errors.append(f"{tag}.status: con una prova o un documento esaminati e livello non assegnabile lo stato è DA_CONFERMARE (con reason), non {status}")
            if status == "DA_CONFERMARE" and examined:
                results += 1
        if status == "NON_VERIFICABILE" and not cited:
            errors.append(f"{tag}: NON_VERIFICABILE richiede la prova o il documento citati e non forniti (examined false)")
        if status == "CONFLITTO_FONTI":
            if trl is not None:
                errors.append(f"{tag}.trl: con CONFLITTO_FONTI il livello è null finché la discrepanza non è risolta")
            if len({e["ref"] for e in examined}) < 2:
                errors.append(f"{tag}: CONFLITTO_FONTI richiede almeno due prove o documenti distinti ed esaminati (examined true, datati)")
            if not _text(it.get("conflict_note")):
                errors.append(f"{tag}.conflict_note: descrivere la discordanza tra le prove")
        if status in ("NON_VERIFICABILE", "CONFLITTO_FONTI"):
            source_block = True

        declared = it.get("declared_trl")
        if declared is not None:
            if isinstance(declared, bool) or not isinstance(declared, int) or not 1 <= declared <= 9:
                errors.append(f"{tag}.declared_trl: intero tra 1 e 9 oppure null")
            elif trl is not None and trl != declared and not _text(it.get("reason")):
                errors.append(f"{tag}: livello assegnato diverso da quello dichiarato senza reason")
            if trl is None and not any(e["kind"] == "dichiarazione" for e in valid):
                errors.append(f"{tag}.declared_trl: registrare la dichiarazione tra le evidenze (kind dichiarazione)")

        if trl is None or status != "VERIFICATO":
            gaps = it.get("gaps")
            if status != "NON_APPLICABILE" and (not isinstance(gaps, list) or not gaps or not all(_text(g) for g in gaps)):
                errors.append(f"{tag}.gaps: lacune e prove necessarie richieste per un livello non verificato")

    _pending(doc, errors)

    # esito: precedenza comune (references/innovation-contract.md)
    if outcome is not None:
        if results and outcome in ("BLOCCATO_DA_DATI", "BLOCCATO_DA_FONTI"):
            errors.append("outcome: un esito BLOCCATO non è ammesso con un risultato (livello assegnato o prova esaminata registrata): usare PARZIALE")
        if not results:
            data_missing = tech is None or env is None or not scale_ok
            want = "BLOCCATO_DA_FONTI" if source_block and not data_missing else "BLOCCATO_DA_DATI"
            if outcome != want:
                why = ("l'unico ostacolo sono le fonti (prova citata non fornita o in conflitto)" if want == "BLOCCATO_DA_FONTI"
                       else "mancano dati che l'utente può dare (tecnologia, ambiente d'uso, scala con nome, versione e fonte, prove)")
                errors.append(f"outcome: senza risultati l'esito è {want}: {why}")
        if outcome == "COMPLETO":
            if not scale_ok:
                errors.append("outcome COMPLETO incompatibile con scala senza nome, versione e fonte")
            if tech is None or env is None:
                errors.append("outcome COMPLETO incompatibile con tecnologia o ambiente d'uso null")
            if not tech_verified:
                errors.append("outcome COMPLETO richiede un livello tecnologico VERIFICATO")
            if any(s in OPEN for s in statuses):
                errors.append("outcome COMPLETO incompatibile con valutazioni MANCANTE, DICHIARATO, IPOTESI, DA_CONFERMARE, NON_VERIFICABILE o CONFLITTO_FONTI")
    return errors


def main(argv):
    return _run(argv, "validate_readiness.py", validate)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
