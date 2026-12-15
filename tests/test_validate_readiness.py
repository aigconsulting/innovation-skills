import copy
import json
import pathlib
import unittest

from scripts.validate_readiness import validate

EXAMPLE = pathlib.Path(__file__).resolve().parents[1] / "innovation-technology-readiness" / "references" / "example-readiness.json"


def sample():
    return copy.deepcopy(json.loads(EXAMPLE.read_text(encoding="utf-8")))


def item(doc, iid):
    return next(i for i in doc["assessments"] if i["id"] == iid)


class ValidateReadiness(unittest.TestCase):
    def bad(self, doc, fragment):
        errs = validate(doc)
        self.assertTrue(any(fragment in e for e in errs), f"{fragment!r} non trovato in {errs}")

    def test_example_passes(self):
        self.assertEqual(validate(sample()), [])

    def test_level_needs_examined_proof_with_descriptor(self):
        a = sample()
        for e in item(a, "TRL-01")["evidence"]:
            e["examined"] = False
        self.bad(a, "senza una prova esaminata")

    def test_declaration_alone_is_not_proof(self):
        a = sample(); i = item(a, "TRL-01")
        i["evidence"] = [e for e in i["evidence"] if e["kind"] == "dichiarazione"]
        self.bad(a, "senza una prova esaminata")

    def test_scale_must_be_declared(self):
        a = sample(); a["context"]["scale"]["version"] = None
        self.bad(a, "senza scala dichiarata")
        a = sample(); a["context"]["scale"] = None
        self.bad(a, "senza scala dichiarata")

    def test_completo_needs_complete_scale(self):
        a = sample(); a["outcome"] = "COMPLETO"; a["context"]["scale"]["source"] = None
        self.bad(a, "incompatibile con scala senza")

    def test_lower_levels_must_be_met(self):
        a = sample(); item(a, "TRL-01")["descriptors_met"] = [1, 2, 3, 5]
        self.bad(a, "tutti i livelli da 1 a 5")

    def test_lower_levels_not_presumed(self):
        a = sample(); i = item(a, "TRL-01")
        i["evidence"] = [e for e in i["evidence"] if e.get("levels") != [2]]
        self.bad(a, "i livelli inferiori non si presumono")

    def test_verificato_needs_verified_scale(self):
        a = sample(); a["context"]["scale"]["status"] = "DICHIARATO"
        self.bad(a, "scala con stato VERIFICATO")
        item(a, "TRL-01")["status"] = "DA_CONFERMARE"
        self.assertEqual(validate(a), [])

    def test_environment_null_allowed_without_level(self):
        a = sample(); a["context"]["environment_of_use"] = None
        self.bad(a, "richiesto se è assegnato un livello")
        a = sample(); a["context"]["environment_of_use"] = None
        i = item(a, "TRL-01"); i["trl"] = None; i["status"] = "MANCANTE"; i["descriptors_met"] = None
        i["reason"] = "nessuna prova"; i["gaps"] = ["prove"]
        i["evidence"] = [e for e in i["evidence"] if e["kind"] == "dichiarazione"]
        a["outcome"] = "BLOCCATO_DA_DATI"
        self.assertEqual(validate(a), [])

    def test_environment_placeholder_text_must_be_text_or_null(self):
        a = sample(); a["context"]["environment_of_use"] = ""
        self.bad(a, "testo oppure null")

    def test_conflitto_fonti_status_without_level(self):
        a = sample(); i = item(a, "TRL-01"); i["trl"] = None; i["status"] = "CONFLITTO_FONTI"
        i["descriptors_met"] = None; i["reason"] = "rapporti incompatibili"; i["gaps"] = ["chiarire"]
        a["outcome"] = "BLOCCATO_DA_FONTI"
        self.bad(a, "conflict_note")
        i["conflict_note"] = "Due prove esaminate danno esiti incompatibili sullo stesso descrittore"
        self.assertEqual(validate(a), [])

    def test_trl_only_on_technology_dimension(self):
        a = sample(); i = item(a, "TRL-02"); i["trl"] = 4; i["status"] = "DICHIARATO"
        self.bad(a, "solo alla dimensione tecnologica")

    def test_trl_range_and_bool(self):
        for v in (0, 10, True, 4.5):
            a = sample(); item(a, "TRL-01")["trl"] = v
            self.bad(a, "intero tra 1 e 9")

    def test_null_level_needs_reason_and_gaps(self):
        a = sample(); i = item(a, "TRL-02"); i["reason"] = None
        self.bad(a, "motivo richiesto")
        a = sample(); item(a, "TRL-02")["gaps"] = []
        self.bad(a, "lacune e prove necessarie")

    def test_declared_level_registered_as_declaration(self):
        a = sample(); i = item(a, "TRL-02"); i["declared_trl"] = 7
        self.bad(a, "registrare la dichiarazione")

    def test_verified_needs_dated_proof(self):
        a = sample(); item(a, "TRL-01")["evidence"][0]["date"] = None
        self.bad(a, "VERIFICATO richiede la data della prova")

    def test_no_commercial_readiness_or_conformity_fields(self):
        for key in ("pronto_mercato", "conforme_iso", "iso_conformity"):
            a = sample(); item(a, "TRL-01")[key] = True
            self.bad(a, "campo non ammesso")

    def test_unknown_scale_fields_stay_null(self):
        a = sample(); a["context"]["scale"]["version"] = None
        item(a, "TRL-01").update(trl=None, status="DICHIARATO", reason="scala senza versione: livello non assegnabile")
        self.bad(a, "i livelli coperti da una prova si indicano solo con la scala dichiarata")
        for e in item(a, "TRL-01")["evidence"]:
            if "levels" in e:
                e["claimed_levels"] = e.pop("levels")
        self.bad(a, "lo stato è DA_CONFERMARE")
        item(a, "TRL-01")["status"] = "DA_CONFERMARE"
        self.assertEqual(validate(a), [])

    def test_status_outside_vocabulary_and_outcome(self):
        a = sample(); item(a, "TRL-02")["status"] = "STATO_INESISTENTE"
        self.bad(a, "fuori dal vocabolario")
        a = sample(); a.pop("outcome_reason")
        self.bad(a, "outcome_reason")


    # Tema 6: schema completato (Esiti, campione, ambiente di prova, livelli attribuiti, pending_decisions)
    def blocked_no_proof(self):
        a = sample(); i = item(a, "TRL-01")
        i.update(trl=None, status="DICHIARATO", descriptors_met=None, reason="Livello dichiarato dal fornitore, senza prove",
                 evidence=[e for e in i["evidence"] if e["kind"] == "dichiarazione"])
        a["outcome"] = "BLOCCATO_DA_DATI"
        return a

    def test_technology_null_allowed_without_level(self):
        a = self.blocked_no_proof(); a["context"]["technology"] = None
        self.assertEqual(validate(a), [])
        a = sample(); a["context"]["technology"] = None
        self.bad(a, "context.technology: richiesta se è assegnato un livello")
        a = sample(); a["context"]["technology"] = "non indicata"
        self.bad(a, "context.technology: testo oppure null")

    def test_refusal_needs_no_fictitious_assessment(self):
        a = self.blocked_no_proof(); a["assessments"] = []
        self.assertEqual(validate(a), [])
        a["outcome"] = "PARZIALE"
        self.bad(a, "elenco non vuoto richiesto")

    def test_examined_proof_without_level_is_da_confermare(self):
        a = sample(); a["context"]["scale"] = None
        i = item(a, "TRL-01"); i.update(trl=None, descriptors_met=None, status="MANCANTE", reason="Scala non fornita")
        for e in i["evidence"]:
            if "levels" in e:
                e["claimed_levels"] = e.pop("levels")
        self.bad(a, "MANCANTE non ammette prove")
        i["status"] = "DA_CONFERMARE"
        self.assertEqual(validate(a), [])
        a["outcome"] = "BLOCCATO_DA_DATI"
        self.bad(a, "un esito BLOCCATO non è ammesso se esiste un risultato")

    def test_sample_size_and_test_environment(self):
        a = sample(); e = item(a, "TRL-01")["evidence"][4]
        self.assertEqual(e["sample_size"], 2000)
        e["sample_unit"] = None
        self.bad(a, "un campione richiede l'unità")
        a = sample(); item(a, "TRL-01")["evidence"][4]["sample_size"] = 0
        self.bad(a, "numero positivo oppure null")
        a = sample(); d = item(a, "TRL-01")["evidence"][5]; d.update(sample_size=10, sample_unit="campioni")
        self.bad(a, "solo da una prova o un documento esaminati")

    def test_claimed_levels_are_not_levels(self):
        a = sample(); item(a, "TRL-01")["evidence"][5]["levels"] = [6]
        self.bad(a, "solo una prova copre livelli")
        a = sample(); item(a, "TRL-01")["evidence"][5]["claimed_levels"] = [6]
        self.assertEqual(validate(a), [])
        a = sample(); item(a, "TRL-01")["evidence"][5]["claimed_levels"] = [12]
        self.bad(a, "elenco di interi 1-9")

    def test_cited_proof_partial_date_and_non_verificabile(self):
        a = self.blocked_no_proof(); i = item(a, "TRL-01")
        i["evidence"].append({"ref": "Rapporto della prova sul campo, citato e non fornito", "kind": "prova",
                              "date": "2026-01", "examined": False, "descriptor": None})
        i["status"] = "NON_VERIFICABILE"; i["reason"] = "Rapporto citato ma non fornito"
        a["outcome"] = "BLOCCATO_DA_FONTI"
        self.assertEqual(validate(a), [])
        i["evidence"][-1]["examined"] = True
        self.bad(a, "AAAA-MM o AAAA solo per una fonte citata")

    def test_outcome_precedence(self):
        a = self.blocked_no_proof(); i = item(a, "TRL-01")
        i["evidence"].append({"ref": "Rapporto citato e non fornito", "kind": "prova", "date": None, "examined": False})
        i["status"] = "NON_VERIFICABILE"
        self.bad(a, "senza risultati l'esito è BLOCCATO_DA_FONTI")
        a["outcome"] = "BLOCCATO_DA_FONTI"; a["context"]["scale"] = None
        self.bad(a, "senza risultati l'esito è BLOCCATO_DA_DATI")
        a["outcome"] = "BLOCCATO_DA_DATI"
        self.assertEqual(validate(a), [])

    def test_conflict_needs_two_examined_proofs(self):
        a = self.blocked_no_proof(); i = item(a, "TRL-01")
        i["evidence"].append({"ref": "Rapporto A", "kind": "prova", "date": "2026-02-10", "examined": True})
        i.update(status="CONFLITTO_FONTI", conflict_note="Esiti opposti sullo stesso descrittore")
        a["outcome"] = "BLOCCATO_DA_FONTI"
        self.bad(a, "almeno due prove o documenti distinti ed esaminati")
        i["evidence"].append({"ref": "Rapporto B", "kind": "prova", "date": "2026-02-24", "examined": True})
        self.assertEqual(validate(a), [])
        i["trl"] = 5
        self.bad(a, "con CONFLITTO_FONTI il livello è null")

    def test_completo_without_gaps(self):
        a = sample(); a["outcome"] = "COMPLETO"; a.pop("outcome_reason")
        self.bad(a, "outcome COMPLETO incompatibile con valutazioni MANCANTE")
        a["assessments"] = [item(a, "TRL-01")]
        self.assertEqual(validate(a), [])
        a["context"]["environment_of_use"] = None
        self.bad(a, "richiesto se è assegnato un livello")

    def test_pending_decisions_and_text_rules(self):
        a = sample(); a["pending_decisions"] = ["n.d."]
        self.bad(a, "pending_decisions")
        a = sample(); item(a, "TRL-02")["reason"] = "La tecnologia è quindi pronta per il mercato"
        self.bad(a, "prontezza commerciale")
        a = sample(); item(a, "TRL-03")["reason"] = "Il sistema è conforme alla norma"
        self.bad(a, "non attesta conformità")


if __name__ == "__main__":
    unittest.main()
