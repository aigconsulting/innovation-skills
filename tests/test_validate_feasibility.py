import copy
import json
import pathlib
import unittest

from scripts.validate_feasibility import validate, STATUSES, OUTCOMES

ROOT = pathlib.Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "innovation-feasibility-planner" / "references" / "example-feasibility.json"


def sample():
    return copy.deepcopy(json.loads(EXAMPLE.read_text(encoding="utf-8")))


def dim(doc, name):
    return next(d for d in doc["dimensions"] if d["dimension"] == name)


def proof(ref="Documento demo", date="2026-02-20", kind="documento", **kw):
    e = {"ref": ref, "kind": kind, "date": date, "examined": True}
    e.update(kw)
    return e


def complete():
    """Scheda COMPLETO valida: quattro dimensioni VERIFICATO, nessuna cifra null."""
    a = sample()
    a["outcome"] = "COMPLETO"; a.pop("outcome_reason")
    for n, d in enumerate(a["dimensions"]):
        d["status"] = "VERIFICATO"
        d["summary"] = f"Sintesi {d['dimension']}"
        d["reason"] = None
        d["gaps"] = []
        d["sources_to_consult"] = []
        d["evidence"] = [proof(f"Documento {d['dimension']} (dato sintetico)")]
    dim(a, "economica")["figures"] = [{
        "id": "FIG-02", "description": "Costo prototipo", "status": "VERIFICATO", "value": 12000,
        "unit": "EUR", "source": "Preventivo demo", "date": "2026-02-10", "reason": None,
        "evidence": [proof("Preventivo demo", "2026-02-10")]}]
    return a


class ValidateFeasibility(unittest.TestCase):
    def bad(self, doc, fragment):
        errs = validate(doc)
        self.assertTrue(any(fragment in e for e in errs), f"{fragment!r} non trovato in {errs}")

    def test_example_passes(self):
        self.assertEqual(validate(sample()), [])

    def test_complete_sample_passes(self):
        self.assertEqual(validate(complete()), [])

    def test_vocabulary_lists_allowed(self):
        a = sample(); dim(a, "tecnica")["status"] = "INVENTATO"
        errs = validate(a)
        self.assertTrue(any("tecnica.status" in e for e in errs))
        self.assertEqual(set(STATUSES) & set(OUTCOMES), set())
        a = sample(); a["outcome"] = "QUASI"
        self.bad(a, "COMPLETO")

    def test_four_dimensions_required_once(self):
        a = sample(); a["dimensions"].pop()
        self.bad(a, "manca la dimensione normativa")
        a = sample(); a["dimensions"].append(copy.deepcopy(a["dimensions"][0]))
        self.bad(a, "duplicata")

    def test_verificato_needs_examined_dated_source(self):
        a = sample(); dim(a, "tecnica")["evidence"][0]["examined"] = False
        self.bad(a, "VERIFICATO richiede")
        a = sample(); dim(a, "tecnica")["evidence"][0]["date"] = None
        self.bad(a, "VERIFICATO richiede")

    def test_chat_declaration_never_verifies(self):
        a = sample()
        dim(a, "tecnica")["evidence"] = [proof("Messaggio utente 2026-02-20", kind="dichiarazione")]
        self.bad(a, "una dichiarazione in chat non basta")
        dim(a, "tecnica")["status"] = "DICHIARATO"
        dim(a, "tecnica")["figures"] = []
        dim(a, "tecnica")["gaps"] = ["Documento di prova"]
        self.assertEqual(validate(a), [])

    def test_dichiarato_needs_reference(self):
        a = sample(); dim(a, "organizzativa")["evidence"] = []
        self.bad(a, "DICHIARATO richiede il riferimento")

    def test_conflitto_fonti_two_distinct_documents(self):
        a = sample(); d = dim(a, "economica")
        d["figures"] = [{
            "id": "FIG-02", "description": "Costo fornitura", "status": "CONFLITTO_FONTI", "value": None,
            "unit": None, "source": None, "date": None, "reason": "Due preventivi discordanti",
            "conflict_note": "Preventivi A e B differiscono",
            "evidence": [proof("Preventivo A", "2026-02-10", value=100), proof("Preventivo B", "2026-02-11", value=120)]}]
        d["status"] = "DA_CONFERMARE"; d["summary"] = "Costi da confermare"; d["reason"] = "Preventivi discordanti"
        d["gaps"] = ["Preventivo definitivo"]
        self.assertEqual(validate(a), [])
        f = d["figures"][0]
        f["evidence"][1]["ref"] = "Preventivo A"
        self.bad(a, "due fonti documentali distinte")
        f["evidence"][1] = proof("Messaggio", kind="dichiarazione")
        self.bad(a, "due fonti documentali distinte")
        f["evidence"] = [proof("Preventivo A", value=100), proof("Preventivo B", value=120)]
        f["value"] = 110
        self.bad(a, "valore è null")
        f["value"] = None; f["conflict_note"] = None
        self.bad(a, "conflict_note")

    def test_null_with_reason_no_placeholders(self):
        a = sample(); f = dim(complete(), "economica")["figures"][0]
        a = complete(); f = dim(a, "economica")["figures"][0]
        f.update(value=None, unit=None, source=None, date=None, status="DA_CONFERMARE", reason="Non fornito dall'utente")
        self.assertEqual([e for e in validate(a) if "FIG-02" in e or "figur" in e.lower()], [])
        f["reason"] = None
        self.bad(a, "motivo richiesto")
        f["reason"] = "Non fornito"; f["unit"] = "n.d."
        self.bad(a, "FIG-02.unit")
        f["unit"] = None; f["value"] = "TBD"
        self.bad(a, "FIG-02.value")

    def test_placeholder_in_subject_scope_summary(self):
        for fld in ("subject", "scope"):
            a = sample(); a["context"][fld] = "non indicato"
            self.bad(a, f"context.{fld}")
            a = sample(); a["context"][fld] = "unknown"
            self.bad(a, f"context.{fld}")
        a = sample(); dim(a, "tecnica")["summary"] = "ignoto"
        self.bad(a, "tecnica.summary")
        a = sample(); a["context"]["subject"] = None
        self.assertEqual(validate(a), [])

    def test_zero_only_as_examined_measure(self):
        a = complete(); f = dim(a, "economica")["figures"][0]
        f["value"] = 0
        self.assertEqual(validate(a), [])
        f["status"] = "DICHIARATO"; f["evidence"] = [proof("Messaggio", kind="dichiarazione")]
        self.bad(a, "0 ammesso solo")

    def test_value_requires_unit_source_date(self):
        a = complete(); f = dim(a, "economica")["figures"][0]; f["unit"] = None
        self.bad(a, "un valore richiede unit, source e date")

    def test_value_cited_unexamined_source_is_dichiarato(self):
        a = sample(); d = dim(a, "economica")
        d["status"] = "DICHIARATO"; d["summary"] = "Costi riferiti dall'utente"; d["reason"] = None
        d["evidence"] = [{"ref": "Studio citato dall'utente il 2026-02-20", "kind": "documento", "date": None, "examined": False}]
        d["figures"] = [{
            "id": "FIG-02", "description": "Costo riferito", "status": "DICHIARATO", "value": 5000, "unit": None,
            "source": "Studio citato, non fornito", "date": None, "reason": None,
            "evidence": [{"ref": "Studio citato dall'utente il 2026-02-20", "kind": "documento", "date": None, "examined": False}]}]
        self.assertEqual(validate(a), [])
        d["figures"][0]["status"] = "VERIFICATO"
        self.bad(a, "VERIFICATO richiede")

    def test_analysis_items_only_ipotesi_or_da_confermare(self):
        a = sample(); h = dim(a, "tecnica")["risks"][0]
        h["status"] = "DICHIARATO"; h["evidence"] = [proof("Messaggio", kind="dichiarazione")]
        self.bad(a, "solo IPOTESI o DA_CONFERMARE")
        h["status"] = "DA_CONFERMARE"; h["evidence"] = []
        self.assertEqual(validate(a), [])

    def test_open_hypothesis_needs_verification_activity(self):
        a = sample(); dim(a, "tecnica")["hypotheses"][0]["verification_refs"] = []
        self.bad(a, "almeno un'attività di verifica")
        a = sample(); dim(a, "tecnica")["hypotheses"][0]["verification_refs"] = ["VER-09"]
        self.bad(a, "VER-09 non esiste")
        a = sample(); a["verification_activities"][0]["hypothesis_refs"] = ["IPO-09"]
        self.bad(a, "IPO-09 non esiste")

    def test_verification_activity_is_proposal_without_results(self):
        a = sample(); a["verification_activities"][0]["status"] = "VERIFICATO"
        self.bad(a, "PROPOSTA o DECISIONE_APPROVATA")
        a = sample(); a["verification_activities"][0]["result"] = "Superata"
        self.bad(a, "campo non ammesso")
        a = sample(); a["verification_activities"][0]["acceptance_criteria"] = "TBD"
        self.bad(a, "acceptance_criteria")
        a = sample(); a["verification_activities"][0]["stage"] = "produzione"
        self.bad(a, "stage")
        a = sample(); a["verification_activities"][0]["stage"] = "pilota"
        self.assertEqual(validate(a), [])

    def test_approved_activity_needs_approval_reference(self):
        a = sample(); v = a["verification_activities"][0]; v["status"] = "DECISIONE_APPROVATA"
        self.bad(a, "approval")
        v["approval"] = {"ref": "Messaggio utente di approvazione", "date": "2026-02-25"}
        self.assertEqual(validate(a), [])

    def test_non_applicabile_needs_reason_and_reference(self):
        a = sample(); d = dim(a, "normativa")
        d.update(status="NON_APPLICABILE", summary=None, gaps=[], sources_to_consult=[])
        self.bad(a, "NON_APPLICABILE richiede il riferimento")
        d["evidence"] = [proof("Messaggio utente 2026-02-20", kind="dichiarazione")]
        self.assertEqual(validate(a), [])
        d["reason"] = None
        self.bad(a, "reason: motivo richiesto")
        d["reason"] = "Esperimento interno di ricerca"; d["figures"] = [copy.deepcopy(dim(complete(), "economica")["figures"][0])]
        self.bad(a, "NON_APPLICABILE non ammette")

    def test_mancante_rules(self):
        a = sample(); d = dim(a, "economica"); d["evidence"] = [proof()]
        self.bad(a, "MANCANTE non ammette evidenze")
        a = sample(); dim(a, "economica")["summary"] = "Costi bassi"
        self.bad(a, "la sintesi è null")
        a = sample(); dim(a, "economica")["gaps"] = []
        self.bad(a, "gaps")

    def test_normativa_requires_source_category(self):
        a = sample(); dim(a, "normativa")["sources_to_consult"] = []
        self.bad(a, "categoria di fonte")

    def test_outcome_reason_required(self):
        a = sample(); a.pop("outcome_reason")
        self.bad(a, "outcome_reason")
        a = sample(); a["outcome_reason"] = "n/d"
        self.bad(a, "outcome_reason")

    def test_blocked_da_dati_without_data(self):
        a = sample()
        for d in a["dimensions"]:
            d.update(status="MANCANTE", summary=None, reason="Nessun dato", evidence=[], figures=[], risks=[],
                     hypotheses=[], gaps=["Dati"], sources_to_consult=["Fonti ufficiali"])
        a["verification_activities"] = []
        a["context"].update(subject=None, scope=None)
        a["outcome"] = "BLOCCATO_DA_DATI"
        self.assertEqual(validate(a), [])
        a["outcome"] = "PARZIALE"
        self.bad(a, "BLOCCATO_DA_DATI")
        a["outcome"] = "BLOCCATO_DA_FONTI"
        self.bad(a, "BLOCCATO_DA_DATI")

    def test_blocked_da_fonti_with_unverifiable_cited_document(self):
        a = sample()
        for d in a["dimensions"]:
            d.update(status="MANCANTE", summary=None, reason="Nessun dato", evidence=[], figures=[], risks=[],
                     hypotheses=[], gaps=["Dati"], sources_to_consult=["Fonti ufficiali"])
        a["verification_activities"] = []
        d = dim(a, "economica")
        d.update(status="NON_VERIFICABILE", reason="Studio citato e non fornito",
                 evidence=[{"ref": "Studio del consulente citato dall'utente", "kind": "documento", "date": None, "examined": False}])
        a["outcome"] = "BLOCCATO_DA_FONTI"
        # precedenza: con dimensioni MANCANTE (dati che l'utente può dare) l'esito è BLOCCATO_DA_DATI
        self.bad(a, "senza risultati l'esito è BLOCCATO_DA_DATI")
        a["outcome"] = "BLOCCATO_DA_DATI"
        self.assertEqual(validate(a), [])
        for d in a["dimensions"]:
            d.update(status="NON_VERIFICABILE", reason="Studio citato e non fornito",
                     evidence=[{"ref": "Studio del consulente citato dall'utente", "kind": "documento", "date": None, "examined": False}])
        self.bad(a, "BLOCCATO_DA_FONTI")
        a["outcome"] = "BLOCCATO_DA_FONTI"
        self.assertEqual(validate(a), [])

    def test_blocked_not_allowed_with_registered_data(self):
        a = sample(); a["outcome"] = "BLOCCATO_DA_DATI"
        self.bad(a, "esito BLOCCATO non è ammesso")

    def test_completo_requires_known_subject_and_scope(self):
        a = complete(); a["context"]["scope"] = None
        self.bad(a, "perimetro ignoto")
        a = complete(); a["context"]["subject"] = None
        self.bad(a, "soggetto ignoto")

    def test_completo_requires_all_dimensions_verified(self):
        a = complete(); dim(a, "organizzativa")["status"] = "DICHIARATO"
        dim(a, "organizzativa")["gaps"] = ["Documento"]
        self.bad(a, "dimensione organizzativa in stato DICHIARATO")
        a = complete(); d = dim(a, "normativa")
        d.update(status="NON_APPLICABILE", summary=None, reason="Ricerca interna",
                 evidence=[proof("Messaggio utente", kind="dichiarazione")])
        self.assertEqual(validate(a), [])

    def test_completo_not_with_unexamined_sources_or_null_figures(self):
        a = complete(); dim(a, "tecnica")["evidence"].append(
            {"ref": "Rapporto citato", "kind": "documento", "date": None, "examined": False})
        self.bad(a, "fonti non esaminate")
        a = complete(); f = dim(a, "economica")["figures"][0]
        f.update(value=None, unit=None, source=None, date=None, status="DA_CONFERMARE", reason="Preventivo non ancora arrivato")
        self.bad(a, "cifre essenziali null")
        self.bad(a, "MANCANTE, DA_CONFERMARE")

    def test_completo_allows_open_hypotheses_with_verification(self):
        a = complete()
        self.assertTrue(dim(a, "tecnica")["hypotheses"])
        self.assertEqual(validate(a), [])

    def test_no_final_judgement_without_examined_evidence(self):
        a = sample()
        a["feasibility_judgement"] = {"value": "fattibile", "status": "PROPOSTA", "basis_refs": ["DIM-01"]}
        self.bad(a, "nessun giudizio finale")
        a = complete()
        a["feasibility_judgement"] = {"value": "fattibile", "status": "PROPOSTA",
                                      "basis_refs": ["DIM-01", "DIM-02", "DIM-03", "DIM-04"]}
        self.assertEqual(validate(a), [])
        a["feasibility_judgement"]["basis_refs"] = ["DIM-01"]
        self.bad(a, "manca la dimensione applicabile")
        a["feasibility_judgement"]["basis_refs"] = ["DIM-01", "DIM-02", "DIM-03", "DIM-04", "DIM-09"]
        self.bad(a, "DIM-09 non esiste")

    def test_judgement_is_proposal_with_conditions(self):
        a = complete(); refs = ["DIM-01", "DIM-02", "DIM-03", "DIM-04"]
        a["feasibility_judgement"] = {"value": "fattibile_con_condizioni", "status": "PROPOSTA", "basis_refs": refs}
        self.bad(a, "conditions")
        a["feasibility_judgement"]["conditions"] = ["Esito positivo della prova in linea"]
        self.assertEqual(validate(a), [])
        a["feasibility_judgement"]["status"] = "VERIFICATO"
        self.bad(a, "feasibility_judgement.status")
        a["feasibility_judgement"].update(status="DECISIONE_APPROVATA")
        self.bad(a, "feasibility_judgement.approval")
        a["feasibility_judgement"]["approval"] = {"ref": "Messaggio utente", "date": "2026-03-01"}
        self.assertEqual(validate(a), [])
        a["feasibility_judgement"]["value"] = "garantita"
        self.bad(a, "feasibility_judgement.value")

    def test_judgement_basis_needs_proof(self):
        a = complete(); a["feasibility_judgement"] = {
            "value": "fattibile", "status": "PROPOSTA", "basis_refs": ["DIM-01", "DIM-02", "DIM-03", "DIM-04"]}
        dim(a, "tecnica")["evidence"] = [proof("Messaggio", kind="dichiarazione")]
        self.assertTrue(validate(a))

    def test_no_guarantees_legal_or_financial_advice(self):
        for key in ("garanzia", "guarantee", "parere_legale", "consulenza_finanziaria",
                    "conformita_attestata", "roi", "punteggio", "success_probability"):
            a = sample(); dim(a, "economica")[key] = "x"
            self.bad(a, "campo non ammesso")

    def test_ids_format_and_duplicates(self):
        a = sample(); dim(a, "tecnica")["id"] = "X-1"
        self.bad(a, "DIM-nn")
        a = sample(); dim(a, "organizzativa")["id"] = "DIM-01"
        self.bad(a, "id duplicato")
        a = sample(); dim(a, "tecnica")["risks"][0]["id"] = "IPO-01"
        self.bad(a, "RSK-nn")
        a = sample(); a["verification_activities"][1]["id"] = "VER-01"
        self.bad(a, "id duplicato")

    def test_gaps_required_when_not_verified(self):
        a = sample(); dim(a, "organizzativa")["gaps"] = []
        self.bad(a, "gaps")

    def test_dates_and_evidence_shape(self):
        a = sample(); a["context"]["as_of"] = "domani"
        self.bad(a, "as_of")
        a = sample(); dim(a, "tecnica")["evidence"][0]["examined"] = "si"
        self.bad(a, "examined")
        a = sample(); dim(a, "tecnica")["evidence"][0]["kind"] = "voce"
        self.bad(a, "kind")

    def test_placeholder_rejected_only_as_whole_value(self):
        for ph in ("non fornita", "Non noti", "sconosciuti", "non indicati", "n.d.", "TBD", "Non fornita."):
            a = sample(); dim(a, "tecnica")["summary"] = ph
            self.bad(a, "tecnica.summary")
            a = sample(); a["context"]["scope"] = ph
            self.bad(a, "context.scope")
        for ok in ("Costi non forniti dal fornitore, stima assente nel documento",
                   "Dati di campo non noti per le cantine fuori regione",
                   "Il volume di produzione è sconosciuto all'utente"):
            a = sample(); dim(a, "tecnica")["summary"] = ok; a["context"]["scope"] = ok
            self.assertEqual(validate(a), [], ok)

    def test_month_date_only_for_cited_unexamined_sources(self):
        a = sample(); d = dim(a, "economica")
        d.update(status="DA_CONFERMARE", summary="Due documenti citati riportano costi diversi (1,2 e 1,8 milioni), non esaminati",
                 reason="Documenti citati e non forniti", gaps=["Documenti originali"], figures=[], evidence=[])
        ev = [{"ref": "Business plan 2026-06 (citato)", "kind": "documento", "date": "2026-06", "examined": False, "value": 1200000},
              {"ref": "Perizia 2026-09 (citata)", "kind": "documento", "date": "2026-09", "examined": False, "value": 1800000}]
        d["figures"] = [{"id": "FIG-02", "description": "Costo impianto", "status": "DA_CONFERMARE", "value": None,
                         "unit": "EUR", "source": "Business plan e perizia, citati", "date": "2026-09",
                         "reason": "Due cifre citate, documenti non esaminati", "evidence": ev}]
        d["evidence"] = ev
        self.assertEqual(validate(a), [])
        ev[0]["examined"] = True
        self.bad(a, "AAAA-MM o AAAA solo per una fonte citata e non esaminata")
        ev[0]["examined"] = False
        d["figures"][0]["status"] = "VERIFICATO"
        self.bad(a, "AAAA-MM o AAAA ammessi solo per cifre non VERIFICATO")
        d["figures"][0]["status"] = "DA_CONFERMARE"; d["figures"][0]["date"] = "2026-13"
        self.bad(a, "FIG-02.date")
        a["context"]["as_of"] = "2026-12"
        self.bad(a, "as_of")

    def test_conflict_needs_examined_documents(self):
        a = sample(); d = dim(a, "economica")
        d["status"] = "CONFLITTO_FONTI"; d["summary"] = None; d["reason"] = "Preventivi discordanti"
        d["conflict_note"] = "A 100, B 120"; d["gaps"] = ["Scelta della fonte"]
        d["evidence"] = [proof("Preventivo A", value=100), proof("Preventivo B", value=120)]
        d["figures"] = []
        a["outcome"] = "PARZIALE"
        self.assertNotIn("CONFLITTO_FONTI richiede", " ".join(validate(a)))
        d["evidence"][1]["examined"] = False
        self.bad(a, "ed esaminate")
        d["status"] = "DA_CONFERMARE"; d["summary"] = "Due preventivi citati discordano (100 e 120)"
        d["conflict_note"] = None
        self.assertNotIn("CONFLITTO_FONTI", " ".join(validate(a)))


    # Precedenza degli esiti e lacune che impediscono COMPLETO
    def test_completo_needs_verified_figures(self):
        a = complete(); self.assertEqual(validate(a), [])
        f = dim(a, "economica")["figures"][0]
        f.update(status="DICHIARATO", evidence=[{"ref": "Messaggio utente 2026-03-01", "kind": "dichiarazione",
                                                 "date": "2026-03-01", "examined": True}])
        self.bad(a, "richiede cifre VERIFICATO")

    def test_blocked_with_data_and_sources_is_blocked_by_data(self):
        a = sample()
        for d in a["dimensions"]:
            d.update(status="MANCANTE", summary=None, reason="Nessun dato", evidence=[], figures=[], risks=[],
                     hypotheses=[], gaps=["Dati"], sources_to_consult=["Fonti ufficiali"])
        a["verification_activities"] = []
        dim(a, "tecnica").update(status="NON_VERIFICABILE", reason="Rapporto citato e non fornito",
                                 evidence=[{"ref": "Rapporto citato", "kind": "documento", "date": None, "examined": False}])
        a["outcome"] = "BLOCCATO_DA_FONTI"
        self.bad(a, "mancano dati che l'utente può dare")


    # Tema 3: parere riferito di terzi: testo DICHIARATO, ipotesi con verifica, nessuna cifra
    def test_third_party_opinion(self):
        a = sample(); d = dim(a, "organizzativa")
        tp = {"ref": "Messaggio dell'utente del 2026-02-20", "kind": "dichiarazione", "date": "2026-02-20",
              "examined": True, "third_party": "reparto IT"}
        d["evidence"] = [tp]
        d["summary"] = "Il reparto IT, secondo l'utente, ritiene semplice l'integrazione col gestionale"
        self.assertEqual(validate(a), [])
        d["figures"] = [{"id": "FIG-09", "description": "Giorni di integrazione secondo il reparto IT", "status": "DICHIARATO",
                         "value": 5, "unit": "giorni", "source": "Reparto IT", "date": "2026-02-20", "reason": None, "evidence": [tp]}]
        self.bad(a, "non diventa una cifra")
        d["figures"] = []
        d["hypotheses"][0].update(origin="dichiarata_dall_utente", status="DICHIARATO", evidence=[tp])
        self.bad(a, "non DICHIARATO")


if __name__ == "__main__":
    unittest.main()
