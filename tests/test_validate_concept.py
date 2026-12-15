import copy
import json
import pathlib
import unittest

from scripts.validate_concept import validate, STATUSES, OUTCOMES

ROOT = pathlib.Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "innovation-concept-designer" / "references" / "example-concept.json"


def sample():
    return copy.deepcopy(json.loads(EXAMPLE.read_text(encoding="utf-8")))


def proof(ref="Documento demo", date="2026-02-20", kind="documento", **kw):
    e = {"ref": ref, "kind": kind, "date": date, "examined": True}
    e.update(kw)
    return e


def alt(doc, aid):
    return next(a for a in doc["alternatives"] if a["id"] == aid)


def assess(a, crit):
    return next(x for x in a["assessments"] if x["criterion"] == crit)


def complete():
    """Scheda COMPLETO valida: esigenze verificate, valutazioni senza lacune, cifre note."""
    d = sample()
    d["outcome"] = "COMPLETO"; d.pop("outcome_reason")
    d["figures"][1].update(status="VERIFICATO", value=3000, unit="EUR", source="Preventivo demo", date="2026-02-10",
                           reason=None, evidence=[proof("Preventivo demo", "2026-02-10")])
    for a in d["alternatives"]:
        for x in a["assessments"]:
            x.update(status="DICHIARATO", note="Valutazione dichiarata dall'utente", reason=None,
                     evidence=[proof("Messaggio utente 2026-03-02", "2026-03-02", kind="dichiarazione")], experiment_refs=[])
    d["gaps"] = []
    d["pending_decisions"] = []
    return d


class ValidateConcept(unittest.TestCase):
    def bad(self, doc, fragment):
        errs = validate(doc)
        self.assertTrue(any(fragment in e for e in errs), f"{fragment!r} non trovato in {errs}")

    def test_example_passes(self):
        self.assertEqual(validate(sample()), [])

    def test_complete_passes(self):
        self.assertEqual(validate(complete()), [])

    def test_vocabulary(self):
        self.assertEqual(set(STATUSES) & set(OUTCOMES), set())
        d = sample(); d["outcome"] = "QUASI"
        self.bad(d, "outcome")
        d = sample(); d["needs"][0]["status"] = "INVENTATO"
        self.bad(d, "NEE-01.status")

    def test_verificato_needs_examined_dated_source(self):
        d = sample(); d["needs"][0]["evidence"][0]["examined"] = False
        self.bad(d, "VERIFICATO richiede")
        d = sample(); d["needs"][0]["evidence"][0]["date"] = None
        self.bad(d, "VERIFICATO richiede")

    def test_chat_declaration_never_verifies(self):
        d = sample(); d["needs"][0]["evidence"] = [proof("Messaggio", kind="dichiarazione")]
        self.bad(d, "una dichiarazione in chat non basta")
        d["needs"][0]["status"] = "DICHIARATO"
        self.assertEqual(validate(d), [])

    def test_dichiarato_needs_reference(self):
        d = sample(); d["needs"][1]["evidence"] = []
        self.bad(d, "DICHIARATO richiede il riferimento")

    def test_needs_not_deduced(self):
        d = sample(); d["needs"][0]["origin"] = "ipotesi_analisi"
        self.bad(d, "NEE-01.origin")

    def test_requirement_refers_to_existing_need(self):
        d = sample(); d["requirements"][0]["need_refs"] = ["NEE-09"]
        self.bad(d, "NEE-09 non esiste")
        d = sample(); d["requirements"][0]["need_refs"] = []
        self.bad(d, "need_refs")

    def test_derived_requirement_is_proposal_not_data(self):
        d = sample(); d["requirements"][0]["status"] = "VERIFICATO"
        self.bad(d, "requisito derivato")
        d = sample(); d["requirements"][0]["status"] = "DECISIONE_APPROVATA"
        self.bad(d, "approval")
        d["requirements"][0]["approval"] = {"ref": "Messaggio utente", "date": "2026-03-03"}
        self.assertEqual(validate(d), [])

    def test_no_requirements_without_registered_needs(self):
        d = sample(); d["needs"] = []; d["outcome"] = "BLOCCATO_DA_DATI"
        self.bad(d, "non si derivano requisiti")

    def test_conflitto_fonti_two_distinct_documents(self):
        d = sample()
        d["figures"][1].update(status="CONFLITTO_FONTI", value=None, reason="Due preventivi discordanti",
                               conflict_note="Preventivi A e B differiscono",
                               evidence=[proof("Preventivo A", value=100), proof("Preventivo B", value=120)])
        self.assertEqual(validate(d), [])
        d["figures"][1]["evidence"][1]["ref"] = "Preventivo A"
        self.bad(d, "due fonti documentali distinte")
        d["figures"][1]["evidence"][1] = proof("Messaggio", kind="dichiarazione")
        self.bad(d, "due fonti documentali distinte")
        d["figures"][1]["evidence"] = [proof("Preventivo A", value=100), proof("Preventivo B", value=120)]
        d["figures"][1]["value"] = 110
        self.bad(d, "valore è null")

    def test_null_with_reason_no_placeholders(self):
        d = sample(); d["figures"][1]["reason"] = None
        self.bad(d, "motivo richiesto")
        d = sample(); d["figures"][1]["reason"] = "n.d."
        self.bad(d, "FIG-02.reason")
        d = sample(); d["figures"][1]["unit"] = "TBD"
        self.bad(d, "FIG-02.unit")
        d = sample(); d["context"]["scope"] = "non indicato"
        self.bad(d, "context.scope")
        d = sample(); d["context"]["scope"] = "Costi non forniti dal fornitore, perimetro limitato alla linea 1"
        self.assertEqual(validate(d), [])

    def test_zero_only_as_measure(self):
        d = sample(); d["figures"][1].update(value=0, unit="EUR", source="Messaggio", date="2026-03-02")
        self.bad(d, "0 ammesso solo come misura")

    def test_partial_dates_only_for_unexamined(self):
        d = sample(); d["needs"][1]["evidence"][0].update(kind="documento", date="2026-03", examined=False)
        self.assertEqual(validate(d), [])
        d["needs"][1]["evidence"][0].update(examined=True)
        self.bad(d, "AAAA-MM o AAAA solo per una fonte citata")
        d = sample(); d["needs"][1]["evidence"][0].update(kind="documento", date="2026", examined=False)
        self.assertEqual(validate(d), [])

    def test_figures_not_in_descriptive_fields(self):
        d = sample(); d["alternatives"][1]["description"] = "Kit con costo di 5000 euro"
        self.bad(d, "nessuna cifra con unità")
        d = sample(); d["requirements"][0]["acceptance_criteria"]["text"] = "Ridurre il fermo del 30%"
        self.bad(d, "nessuna cifra con unità")
        d = sample(); d["requirements"][0]["acceptance_criteria"].update(threshold=30)
        self.bad(d, "richiede l'unità")
        d["requirements"][0]["acceptance_criteria"].update(unit="% di riduzione")
        self.bad(d, "threshold_source")
        d["requirements"][0]["acceptance_criteria"].update(threshold_source="Messaggio dell'utente del 2026-03-02")
        self.assertEqual(validate(d), [])

    def test_criterion_is_proposal(self):
        d = sample(); d["requirements"][0]["acceptance_criteria"]["status"] = "VERIFICATO"
        self.bad(d, "mai un fatto")

    def test_five_criteria_and_non_intervenire(self):
        d = sample(); alt(d, "ALT-02")["assessments"].pop()
        self.bad(d, "manca il criterio sostenibilita")
        d = sample(); d["alternatives"].pop(0)
        self.bad(d, "manca l'alternativa non_intervenire")
        d = sample(); alt(d, "ALT-02")["assessments"][0]["criterion"] = "bellezza"
        self.bad(d, "non ammesso")

    def test_requirement_refs_must_exist(self):
        d = sample(); alt(d, "ALT-02")["requirement_refs"] = ["REQ-09"]
        self.bad(d, "REQ-09 non esiste")
        d = sample(); alt(d, "ALT-02")["requirement_refs"] = []
        self.bad(d, "almeno un requisito")

    def test_no_choice_score_or_recommendation_keys(self):
        for key in ("recommended", "score", "ranking", "alternativa_scelta", "roi", "garanzia"):
            d = sample(); d["alternatives"][1][key] = "ALT-02"
            self.bad(d, "campo non ammesso")

    def test_no_merit_text(self):
        for txt in ("Si raccomanda questa soluzione", "È la soluzione migliore", "Funzionerà sicuramente", "Garantiamo il risultato"):
            d = sample(); d["alternatives"][1]["description"] = txt
            self.bad(d, "conclusione di merito")
        d = sample(); d["pending_decisions"].append("Scegliere tra le alternative: la decisione spetta all'utente")
        self.assertEqual(validate(d), [])

    def test_open_assessment_needs_experiment(self):
        d = sample(); assess(alt(d, "ALT-02"), "valore")["experiment_refs"] = []
        self.bad(d, "experiment_refs")
        d = sample(); assess(alt(d, "ALT-02"), "valore")["experiment_refs"] = ["EXP-09"]
        self.bad(d, "EXP-09 non esiste")

    def test_open_hypothesis_needs_experiment(self):
        d = sample(); d["hypotheses"][0]["verification_refs"] = []
        self.bad(d, "verification_refs")

    def test_experiments_are_proposals_without_results(self):
        d = sample(); d["experiments"][0]["status"] = "RIUSCITO"
        self.bad(d, "EXP-01.status")
        d = sample(); d["experiments"][0]["results"] = "ok"
        self.bad(d, "campo non ammesso")
        d = sample(); d["experiments"][0]["status"] = "DECISIONE_APPROVATA"
        self.bad(d, "approval")
        d["experiments"][0]["approval"] = {"ref": "Messaggio utente", "date": "2026-03-03"}
        self.assertEqual(validate(d), [])
        d = sample(); d["experiments"][0]["hypothesis_refs"] = []
        self.bad(d, "hypothesis_refs")

    def test_hypothesis_from_analysis_not_data(self):
        d = sample(); d["hypotheses"][0]["status"] = "DICHIARATO"
        self.bad(d, "solo IPOTESI o DA_CONFERMARE")

    def test_non_applicabile_needs_reference(self):
        d = sample(); x = assess(alt(d, "ALT-02"), "sostenibilita")
        x.update(status="NON_APPLICABILE", reason="Dichiarato dall'utente, non verificato")
        self.bad(d, "NON_APPLICABILE richiede")
        x["evidence"] = [proof("Messaggio utente 2026-03-02", "2026-03-02", kind="dichiarazione")]
        self.assertEqual(validate(d), [])

    def test_outcome_reason_required(self):
        d = sample(); d.pop("outcome_reason")
        self.bad(d, "outcome_reason")

    def test_no_data_blocked(self):
        d = {"context": {"subject": None, "scope": None, "as_of": "2026-03-02", "objectives": []},
             "outcome": "BLOCCATO_DA_DATI", "outcome_reason": "Nessuna esigenza fornita",
             "needs": [], "requirements": [], "figures": [], "hypotheses": [], "risks": [], "experiments": [],
             "alternatives": [{"id": "ALT-01", "kind": "non_intervenire", "description": "Nessun intervento",
                               "requirement_refs": [], "assessments": [
                                   {"criterion": c, "status": "MANCANTE", "note": None, "reason": "Nessun dato fornito",
                                    "evidence": [], "figure_refs": [], "experiment_refs": []}
                                   for c in ("valore", "fattibilita", "costi", "rischi", "sostenibilita")]}],
             "gaps": ["Esigenze e documenti"], "pending_decisions": ["Fornire soggetto, perimetro e documenti"]}
        self.assertEqual(validate(d), [])
        d["outcome"] = "PARZIALE"
        self.bad(d, "senza risultati l'esito è BLOCCATO_DA_DATI")
        d["outcome"] = "BLOCCATO_DA_FONTI"
        self.bad(d, "BLOCCATO_DA_DATI")

    def test_blocked_from_sources(self):
        d = {"context": {"subject": "Progetto citato", "scope": None, "as_of": "2026-03-02", "objectives": []},
             "outcome": "BLOCCATO_DA_FONTI", "outcome_reason": "Studio citato ma non fornito",
             "needs": [{"id": "NEE-01", "statement": "Esigenza descritta in uno studio citato", "origin": "da_documento",
                        "status": "NON_VERIFICABILE", "evidence": [proof("Studio citato dall'utente", None, examined=False)]}],
             "requirements": [], "figures": [], "hypotheses": [], "risks": [], "experiments": [],
             "alternatives": [{"id": "ALT-01", "kind": "non_intervenire", "description": "Nessun intervento",
                               "requirement_refs": [], "assessments": [
                                   {"criterion": c, "status": "MANCANTE", "note": None, "reason": "Nessun dato fornito",
                                    "evidence": [], "figure_refs": [], "experiment_refs": []}
                                   for c in ("valore", "fattibilita", "costi", "rischi", "sostenibilita")]}],
             "gaps": ["Studio da fornire"], "pending_decisions": []}
        self.assertEqual(validate(d), [])
        d["outcome"] = "BLOCCATO_DA_DATI"
        self.bad(d, "BLOCCATO_DA_FONTI")

    def test_blocked_not_allowed_with_data(self):
        d = sample(); d["outcome"] = "BLOCCATO_DA_DATI"
        self.bad(d, "BLOCCATO non è ammesso")

    def test_complete_incompatible_cases(self):
        d = complete(); d["context"]["scope"] = None
        self.bad(d, "perimetro ignoto")
        d = complete(); d["context"]["subject"] = None
        self.bad(d, "soggetto ignoto")
        d = complete(); d["needs"][1]["status"] = "DA_CONFERMARE"
        self.bad(d, "esigenze assenti o non VERIFICATO/DICHIARATO")
        d = complete(); d["figures"][1].update(value=None, status="DA_CONFERMARE", reason="Non fornito")
        self.bad(d, "cifre essenziali null")
        d = complete(); assess(alt(d, "ALT-02"), "costi").update(status="MANCANTE", note=None, evidence=[], reason="Nessun dato")
        self.bad(d, "valutazioni MANCANTE")
        d = complete(); d["needs"][0]["evidence"].append(proof("Documento citato", None, examined=False))
        self.bad(d, "fonti non esaminate")
        d = complete(); d["alternatives"] = [alt(d, "ALT-01")]
        self.bad(d, "almeno un concetto")

    def test_non_json_root_rejected(self):
        self.assertEqual(validate([]), ["radice: deve essere un oggetto"])


    # Precedenza degli esiti e lacune che impediscono COMPLETO
    def test_completo_needs_verified_figures_and_no_gaps(self):
        d = complete(); self.assertEqual(validate(d), [])
        d["gaps"] = ["Dato aperto"]
        self.bad(d, "lacune aperte")
        d = complete(); d["figures"][0]["status"] = "DICHIARATO"
        d["figures"][0]["evidence"] = [proof("Messaggio utente 2026-03-02", "2026-03-02", kind="dichiarazione")]
        self.bad(d, "richiede cifre VERIFICATO")


    # Tema 3: affermazioni di terzi e cifre a parole non diventano cifre né soglie
    def third_party(self):
        return {"ref": "Messaggio dell'utente del 2026-03-02", "kind": "dichiarazione", "date": "2026-03-02",
                "examined": True, "third_party": "capoturno"}

    def test_third_party_claim_is_not_a_figure(self):
        d = sample(); f = d["figures"][1]
        f.update(description="Riduzione dei tempi secondo il capoturno", status="DICHIARATO", value=50, unit="%",
                 source="Capoturno, riferito dall'utente", date="2026-03-02", reason=None, evidence=[self.third_party()])
        self.bad(d, "un'affermazione di terzi riferita dall'utente non diventa una cifra")
        f.update(value=None, unit=None, reason="Effetto riferito a parole dal capoturno, non misurato")
        self.assertEqual(validate(d), [])
        f["evidence"][0]["third_party"] = ""
        self.bad(d, "third_party")

    def test_verbal_quantity_is_not_a_figure(self):
        d = sample(); f = d["figures"][1]
        f.update(description="Dimezzamento dei tempi con il carrello", status="DICHIARATO", value=50, unit="%",
                 source="Messaggio dell'utente", date="2026-03-02", reason=None,
                 evidence=[{"ref": "Messaggio dell'utente del 2026-03-02", "kind": "dichiarazione", "date": "2026-03-02", "examined": True}])
        self.bad(d, "espressa a parole")

    def test_threshold_from_verbal_claim_rejected(self):
        d = sample(); c = d["experiments"][0]["acceptance_criteria"]
        c.update(threshold=50, unit="%", threshold_source="Il capoturno dice che dimezziamo i tempi")
        self.bad(d, "una quantità espressa a parole non fissa una soglia")
        c.update(threshold=None, unit=None, threshold_source=None)
        self.assertEqual(validate(d), [])

    def test_user_hypothesis_is_ipotesi_not_dichiarato(self):
        d = sample(); h = d["hypotheses"][0]
        h.update(origin="dichiarata_dall_utente", status="DICHIARATO", evidence=[self.third_party()])
        self.bad(d, "sono IPOTESI (o DA_CONFERMARE) con verifica, non DICHIARATO")
        h["status"] = "IPOTESI"
        self.assertEqual(validate(d), [])


    # Tema 4: cifra non fornita MANCANTE; conflict_note anche nelle valutazioni
    def test_missing_figure(self):
        d = sample(); self.assertEqual(d["figures"][1]["status"], "MANCANTE")
        d["figures"][1]["value"] = 3000
        self.bad(d, "una cifra MANCANTE ha value null")

    def test_assessment_conflict_needs_note(self):
        d = sample(); x = assess(alt(d, "ALT-02"), "costi")
        x.update(status="CONFLITTO_FONTI", reason="Preventivi discordanti", note=None,
                 evidence=[proof("Preventivo A", "2026-02-10"), proof("Preventivo B", "2026-02-24")])
        self.bad(d, "conflict_note")
        x["conflict_note"] = "I due preventivi riportano importi diversi per lo stesso kit"
        self.assertEqual(validate(d), [])


    # Tema 9: origine delle alternative, niente segnaposto, esperimenti collegati all'alternativa
    def test_alternative_origin(self):
        d = sample(); alt(d, "ALT-02")["origin"] = None
        self.bad(d, "ALT-02.origin")
        d = sample(); alt(d, "ALT-02")["origin"] = "dedotta"
        self.bad(d, "ALT-02.origin")
        d = sample(); alt(d, "ALT-02")["origin"] = "dichiarata_dall_utente"
        self.assertEqual(validate(d), [])

    def test_placeholder_alternative_rejected(self):
        d = sample(); alt(d, "ALT-02")["description"] = "Concetto in corso di definizione, contenuto non descritto"
        self.bad(d, "alternativa segnaposto")

    def test_experiment_must_test_the_alternative(self):
        d = sample(); d["experiments"][0]["alternative_refs"] = []
        self.bad(d, "non verifica questa alternativa")
        d = sample(); d["experiments"][0]["alternative_refs"] = ["ALT-09"]
        self.bad(d, "ALT-09 non esiste")
        d = sample(); d["experiments"][0]["alternative_refs"] = ["ALT-02", "ALT-01"]
        self.assertEqual(validate(d), [])


if __name__ == "__main__":
    unittest.main()
