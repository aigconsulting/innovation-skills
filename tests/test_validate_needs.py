import copy
import json
import pathlib
import unittest

from scripts.validate_needs import validate, STATUSES

EXAMPLE = pathlib.Path(__file__).resolve().parents[1] / "innovation-needs-assessor" / "references" / "example-needs.json"


def sample():
    return copy.deepcopy(json.loads(EXAMPLE.read_text(encoding="utf-8")))


def need(doc, iid):
    return next(i for i in doc["needs"] if i["id"] == iid)


class ValidateNeeds(unittest.TestCase):
    def bad(self, doc, fragment):
        errs = validate(doc)
        self.assertTrue(any(fragment in e for e in errs), f"{fragment!r} non trovato in {errs}")

    def test_example_passes(self):
        self.assertEqual(validate(sample()), [])

    def test_status_outside_vocabulary_lists_allowed(self):
        a = sample(); need(a, "ESI-02")["status"] = "STATO_INESISTENTE"
        errs = validate(a)
        msg = next(e for e in errs if "ESI-02.status" in e)
        for s in STATUSES:
            self.assertIn(s, msg)

    def test_outcome_reason_required(self):
        a = sample(); a.pop("outcome_reason")
        self.bad(a, "outcome_reason")

    def test_completo_incompatible_with_unknown_scope(self):
        a = sample(); a["outcome"] = "COMPLETO"; a["context"]["scope"] = None
        self.bad(a, "perimetro ignoto")

    def test_scope_placeholder_rejected(self):
        a = sample(); a["context"]["scope"] = "N/D"
        self.bad(a, "context.scope")
        a = sample(); a["context"]["scope"] = None
        self.assertEqual(validate(a), [])

    def test_undeclared_need_cannot_be_deduced(self):
        a = sample(); need(a, "ESI-03")["status"] = "DICHIARATO"
        self.bad(a, "non si deduce")
        need(a, "ESI-03")["status"] = "VERIFICATO"
        self.bad(a, "non si deduce")

    def test_user_declared_needs_trace_the_declaration(self):
        a = sample(); need(a, "ESI-02")["evidence"] = []
        self.bad(a, "senza il riferimento alla dichiarazione")

    def test_dichiarato_needs_source_reference(self):
        a = sample(); n = need(a, "ESI-02"); n["origin"] = "ipotesi_analisi"; n["evidence"] = []
        n["status"] = "IPOTESI"; self.assertEqual(validate(a), [])
        n["status"] = "DICHIARATO"
        self.bad(a, "DICHIARATO richiede il riferimento alla fonte")

    def test_verificato_needs_examined_dated_source(self):
        a = sample(); need(a, "ESI-01")["evidence"][0]["examined"] = False
        self.bad(a, "VERIFICATO richiede una fonte esaminata e datata")
        a = sample(); need(a, "ESI-01")["evidence"][0]["date"] = None
        self.bad(a, "VERIFICATO richiede una fonte esaminata e datata")

    def test_declaration_alone_does_not_verify(self):
        a = sample(); need(a, "ESI-01")["evidence"] = [e for e in need(a, "ESI-01")["evidence"] if e["kind"] == "dichiarazione"]
        self.bad(a, "VERIFICATO richiede una fonte esaminata e datata")

    def test_conflitto_fonti(self):
        a = sample(); n = need(a, "ESI-01"); n["status"] = "CONFLITTO_FONTI"; n["gaps"] = ["risolvere"]
        self.bad(a, "conflict_note")
        n["conflict_note"] = "due rapporti con baseline diverse"
        self.assertEqual(validate(a), [])
        n["evidence"] = n["evidence"][:1]
        self.bad(a, "almeno due evidenze")

    def test_baseline_null_needs_reason_and_no_placeholder(self):
        a = sample(); need(a, "ESI-02")["baseline"]["reason"] = None
        self.bad(a, "motivo richiesto quando il valore è null")
        a = sample(); need(a, "ESI-02")["baseline"]["value"] = "n/d"
        self.bad(a, "numero oppure null")
        a = sample(); need(a, "ESI-02")["baseline"]["unit"] = "TBD"
        self.bad(a, "non un segnaposto")

    def test_zero_only_as_examined_measure(self):
        a = sample(); b = need(a, "ESI-02")["baseline"]
        b.update(value=0, unit="%", source="stima", date="2026-02-01", reason=None)
        self.bad(a, "0 ammesso solo come misura")
        a = sample(); need(a, "ESI-01")["baseline"]["value"] = 0
        self.assertEqual(validate(a), [])

    def test_subject_null_only_when_blocked_and_empty(self):
        # tema 4: soggetto e perimetro null ammessi anche con esigenze registrate (esito non COMPLETO)
        a = sample(); a["context"]["subject"] = None; a["context"]["scope"] = None
        self.assertEqual(validate(a), [])
        a["outcome"] = "COMPLETO"
        self.bad(a, "perimetro ignoto")
        a["outcome"] = "PARZIALE"
        a["needs"] = []; a["outcome"] = "BLOCCATO_DA_DATI"; a["outcome_reason"] = "nessun dato"
        self.assertEqual(validate(a), [])
        a = sample(); a["context"]["subject"] = "N/D"
        self.bad(a, "context.subject")
        a = sample(); a["context"]["subject"] = None; a["needs"] = []; a["outcome"] = "BLOCCATO_DA_DATI"
        a["outcome_reason"] = "x"; a["context"]["subject"] = "TBD"
        self.bad(a, "context.subject")

    def test_subject_null_with_needs_only_with_known_scope_and_not_completo(self):
        # soggetto non fornito ma perimetro noto: ammesso con esigenze registrate, esito non COMPLETO
        a = sample(); a["context"]["subject"] = None
        self.assertEqual(validate(a), [])
        # tema 4: ammesso anche senza perimetro (SKILL Procedura 1, caso 5); COMPLETO resta rifiutato
        b = copy.deepcopy(a); b["context"]["scope"] = None
        self.assertEqual(validate(b), [])
        c = copy.deepcopy(a); c["outcome"] = "COMPLETO"
        self.bad(c, "soggetto ignoto")

    def test_textual_placeholders_in_subject_and_scope_rejected(self):
        for text in ("non indicato", "Non fornita.", "sconosciuto", "n.d.", "da definire"):
            a = sample(); a["context"]["subject"] = text
            self.bad(a, "context.subject")
            a = sample(); a["context"]["scope"] = text
            self.bad(a, "context.scope")
        # tema 4: rifiutato solo se il segnaposto è l'intero valore; una precisazione descrittiva è ammessa
        a = sample(); a["context"]["scope"] = "Attrezzaggio (macchine o linee non specificate)"
        self.assertEqual(validate(a), [])
        # un descrittore generico dato dall'utente è ammesso
        a = sample(); a["context"]["subject"] = "Conserviera"; a["context"]["scope"] = "Linea A"
        self.assertEqual(validate(a), [])

    def test_empty_criteria_and_objectives_allowed(self):
        a = sample(); a["context"]["criteria"] = []; a["context"]["objectives"] = []
        for n in a["needs"]:
            n.pop("criteria_refs", None); n.pop("priority", None)
        self.assertEqual(validate(a), [])
        # con criteri vuoti una priorità resta rifiutata
        a2 = sample(); a2["context"]["criteria"] = []
        self.bad(a2, "senza criteria_refs")

    def test_baseline_status_verificato_with_need_declared(self):
        a = sample(); n = need(a, "ESI-01"); n["status"] = "DICHIARATO"; n["baseline"]["status"] = "VERIFICATO"
        self.assertEqual(validate(a), [])
        n["evidence"] = [e for e in n["evidence"] if e["kind"] == "dichiarazione"]
        self.bad(a, "baseline.status: VERIFICATO richiede")
        a = sample(); need(a, "ESI-02")["baseline"]["status"] = "VERIFICATO"
        self.bad(a, "baseline.status: VERIFICATO richiede")
        a = sample(); need(a, "ESI-01")["baseline"]["status"] = "CERTO"
        self.bad(a, "baseline.status")

    # --- observations: dati senza esigenza e conflitti strutturati ---
    def blocked(self, outcome, obs):
        a = sample(); a["needs"] = []; a["outcome"] = outcome; a["outcome_reason"] = "nessuna esigenza dichiarata"
        a["context"].update(subject=None, scope=None, criteria=[]); a["observations"] = obs
        return a

    def declared_obs(self):
        return {"id": "OSS-01", "description": "Fermi macchina", "status": "DICHIARATO", "value": 40,
                "unit": "ore/mese", "source": "Fonte citata dall'utente, non fornita", "date": None, "reason": None,
                "evidence": [{"ref": "Fonte citata dall'utente", "kind": "documento", "date": None, "examined": False}]}

    def conflict_obs(self):
        return {"id": "OSS-02", "description": "Scarti", "status": "CONFLITTO_FONTI", "value": None,
                "unit": "%", "source": None, "date": None, "reason": "Fonti discordanti",
                "conflict_note": "I due rapporti riportano valori diversi (in evidence[].value)",
                "evidence": [{"ref": "Rapporto giugno", "kind": "documento", "date": "2026-06-01", "examined": True, "value": 5},
                             {"ref": "Rapporto settembre", "kind": "documento", "date": "2026-09-01", "examined": True, "value": 8}]}

    def test_observation_declared_without_need_is_blocked_da_dati(self):
        a = self.blocked("BLOCCATO_DA_DATI", [self.declared_obs()])
        self.assertEqual(validate(a), [])
        a["outcome"] = "BLOCCATO_DA_FONTI"
        self.bad(a, "BLOCCATO_DA_DATI")
        a["outcome"] = "BLOCCATO_DA_DATI"
        a["observations"][0]["status"] = "VERIFICATO"
        self.bad(a, "VERIFICATO richiede una fonte esaminata e datata")
        a["observations"][0]["status"] = "DICHIARATO"; a["observations"][0]["evidence"] = []
        self.bad(a, "DICHIARATO richiede il riferimento")
        a["observations"][0]["evidence"] = self.declared_obs()["evidence"]; a["observations"][0]["value"] = 0
        self.bad(a, "0 ammesso solo come misura")
        a["observations"][0]["value"] = "n/d"
        self.bad(a, "numero oppure null")

    def test_observation_conflict_without_need_is_blocked_da_fonti(self):
        a = self.blocked("BLOCCATO_DA_FONTI", [self.conflict_obs()])
        self.assertEqual(validate(a), [])
        a["outcome"] = "BLOCCATO_DA_DATI"
        self.bad(a, "BLOCCATO_DA_FONTI")
        a["outcome"] = "BLOCCATO_DA_FONTI"
        a["observations"][0]["value"] = 6.5   # media: vietata
        self.bad(a, "il valore è null")
        a["observations"][0]["value"] = None; a["observations"][0]["evidence"].pop()
        self.bad(a, "almeno due evidenze")
        a["observations"][0]["evidence"] = self.conflict_obs()["evidence"]; a["observations"][0]["conflict_note"] = None
        self.bad(a, "conflict_note")

    def test_observations_with_needs_and_id_checks(self):
        a = sample(); a["observations"] = [self.declared_obs(), self.conflict_obs()]
        self.assertEqual(validate(a), [])
        a["observations"][1]["id"] = "OSS-01"
        self.bad(a, "id duplicato")
        a["observations"][1]["id"] = "X"
        self.bad(a, "formato OSS-nn")
        a = sample(); a["observations"] = "x"
        self.bad(a, "observations: elenco")

    def test_reported_value_from_cited_unexamined_source(self):
        a = sample(); n = need(a, "ESI-02")
        n["baseline"].update(value=4, unit=None, source="Rapporto interno di ottobre (citato, non fornito)", date=None, reason=None)
        n["evidence"].append({"ref": "Rapporto interno di ottobre (citato)", "kind": "documento", "date": None, "examined": False})
        self.assertEqual(validate(a), [])
        # zero non ammesso senza misura esaminata
        n["baseline"]["value"] = 0
        self.bad(a, "0 ammesso solo come misura")
        n["baseline"]["value"] = 4
        # source sempre richiesta
        n["baseline"]["source"] = None
        self.bad(a, "richiede source")
        n["baseline"]["source"] = "Rapporto interno di ottobre"
        # senza evidenza citata non esaminata: unit e date restano obbligatorie
        n["evidence"].pop()
        self.bad(a, "un valore richiede unit, source e date")
        # con stato diverso da DICHIARATO resta rifiutato
        n["evidence"].append({"ref": "Rapporto citato", "kind": "documento", "date": None, "examined": False})
        n["status"] = "DA_CONFERMARE"
        self.bad(a, "un valore richiede unit, source e date")
        # mai VERIFICATO
        n["status"] = "VERIFICATO"
        self.bad(a, "VERIFICATO richiede una fonte esaminata e datata")

    def test_value_requires_unit_source_date(self):
        a = sample(); need(a, "ESI-01")["baseline"]["unit"] = None
        self.bad(a, "un valore richiede unit, source e date")

    def test_priority_needs_approved_criteria(self):
        a = sample(); need(a, "ESI-01")["criteria_refs"] = []
        self.bad(a, "senza criteria_refs")
        a = sample(); a["context"]["criteria"][0]["approved"] = False
        self.bad(a, "senza criteria_refs")
        a = sample(); need(a, "ESI-02")["score"] = 8
        self.bad(a, "senza criteria_refs")

    def test_no_certain_need(self):
        for key in ("bisogno_certo", "certain_need"):
            a = sample(); need(a, "ESI-01")[key] = True
            self.bad(a, "campo non ammesso")

    def test_gaps_required_when_not_verified(self):
        a = sample(); need(a, "ESI-02")["gaps"] = []
        self.bad(a, "lacune richieste")

    def test_non_intervenire_required(self):
        a = sample(); a["alternatives"] = [x for x in a["alternatives"] if x["kind"] != "non_intervenire"]
        self.bad(a, "non_intervenire")

    def test_empty_needs_only_when_blocked(self):
        a = sample(); a["needs"] = []
        self.bad(a, "elenco non vuoto richiesto")
        a["outcome"] = "BLOCCATO_DA_DATI"; a["outcome_reason"] = "nessuna esigenza dichiarata"; a["context"]["scope"] = None
        self.assertEqual(validate(a), [])

    def test_duplicate_and_bad_id(self):
        a = sample(); need(a, "ESI-02")["id"] = "ESI-01"
        self.bad(a, "id duplicato")
        a = sample(); need(a, "ESI-02")["id"] = "X1"
        self.bad(a, "formato ESI-nn")


    # Precedenza degli esiti e lacune che impediscono COMPLETO
    def complete_needs(self):
        a = sample(); a["outcome"] = "COMPLETO"; a.pop("outcome_reason")
        a["needs"] = [a["needs"][0]]
        a["observations"] = []
        return a

    def test_completo_without_gaps(self):
        a = self.complete_needs()
        self.assertEqual(validate(a), [])
        a["needs"][0]["baseline"].update(value=None, unit=None, source=None, date=None, reason="Non fornita")
        self.bad(a, "baseline null")
        a = self.complete_needs(); a["needs"][0]["status"] = "DICHIARATO"
        self.bad(a, "richiede la baseline VERIFICATO")
        a["needs"][0]["baseline"]["status"] = "VERIFICATO"
        self.assertEqual(validate(a), [])
        a = self.complete_needs(); a["needs"].append(sample()["needs"][2])
        self.bad(a, "non dichiarata dall'utente")

    def test_blocked_not_allowed_with_needs(self):
        a = sample(); a["outcome"] = "BLOCCATO_DA_DATI"
        self.bad(a, "un esito BLOCCATO non è ammesso se esiste un risultato")

    def test_sources_block_only_when_only_obstacle(self):
        a = sample(); a["needs"] = []; a["outcome"] = "BLOCCATO_DA_FONTI"
        a["observations"] = [{"id": "OSS-01", "description": "Scarti di gennaio", "status": "CONFLITTO_FONTI",
                              "value": None, "unit": "%", "source": None, "date": None, "reason": "Fonti discordanti",
                              "conflict_note": "Due rapporti con valori diversi",
                              "evidence": [{"ref": "Rapporto A", "kind": "documento", "date": "2026-01-31", "examined": True, "value": 4.2},
                                           {"ref": "Rapporto B", "kind": "documento", "date": "2026-02-03", "examined": True, "value": 2.8}]}]
        self.assertEqual(validate(a), [])
        a["observations"].append(sample()["observations"][0]); a["observations"][1]["id"] = "OSS-02"
        self.bad(a, "senza risultati l'esito è BLOCCATO_DA_DATI")
        a["outcome"] = "BLOCCATO_DA_DATI"
        self.assertEqual(validate(a), [])


if __name__ == "__main__":
    unittest.main()
