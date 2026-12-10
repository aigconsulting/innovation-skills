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
        self.assertEqual(validate(a), [])

    def test_environment_placeholder_text_must_be_text_or_null(self):
        a = sample(); a["context"]["environment_of_use"] = ""
        self.bad(a, "testo oppure null")

    def test_conflitto_fonti_status_without_level(self):
        a = sample(); i = item(a, "TRL-01"); i["trl"] = None; i["status"] = "CONFLITTO_FONTI"
        i["descriptors_met"] = None; i["reason"] = "rapporti incompatibili"; i["gaps"] = ["chiarire"]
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
        self.assertEqual(validate(a), [])

    def test_status_outside_vocabulary_and_outcome(self):
        a = sample(); item(a, "TRL-02")["status"] = "STATO_INESISTENTE"
        self.bad(a, "fuori dal vocabolario")
        a = sample(); a.pop("outcome_reason")
        self.bad(a, "outcome_reason")


if __name__ == "__main__":
    unittest.main()
