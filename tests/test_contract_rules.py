"""Regole del contratto comune (references/innovation-contract.md) applicate da tutti i validatori."""
import copy
import json
import pathlib
import unittest

from scripts import validate_concept, validate_feasibility, validate_needs, validate_readiness, validate_transfer

ROOT = pathlib.Path(__file__).resolve().parents[1]
CASES = {
    "concept": (validate_concept, "innovation-concept-designer/references/example-concept.json"),
    "feasibility": (validate_feasibility, "innovation-feasibility-planner/references/example-feasibility.json"),
    "needs": (validate_needs, "innovation-needs-assessor/references/example-needs.json"),
    "readiness": (validate_readiness, "innovation-technology-readiness/references/example-readiness.json"),
    "transfer": (validate_transfer, "innovation-transfer-strategist/references/example-transfer.json"),
}


def load(name):
    return copy.deepcopy(json.loads((ROOT / CASES[name][1]).read_text(encoding="utf-8")))


def declarations(node):
    """Tutte le evidenze di tipo dichiarazione nella scheda."""
    if isinstance(node, dict):
        if node.get("kind") == "dichiarazione" and "examined" in node:
            yield node
        for v in node.values():
            yield from declarations(v)
    elif isinstance(node, list):
        for v in node:
            yield from declarations(v)


class ContractRules(unittest.TestCase):
    def check(self, name, doc, fragment=None):
        errs = CASES[name][0].validate(doc)
        if fragment is None:
            self.assertEqual(errs, [], name)
        else:
            self.assertTrue(any(fragment in e for e in errs), f"{name}: {fragment!r} non trovato in {errs}")

    def test_examples_pass(self):
        for name in CASES:
            self.check(name, load(name))

    def test_declaration_is_read_in_chat_and_dated(self):
        """Dichiarazione in chat: examined true e data del messaggio (ammesso); examined false o senza data (rifiutato)."""
        for name in CASES:
            d = load(name)
            decl = list(declarations(d))
            self.assertTrue(decl, f"{name}: l'esempio deve contenere una dichiarazione")
            decl[0]["examined"] = False
            self.check(name, d, "una dichiarazione in chat ha examined true")
            d = load(name)
            list(declarations(d))[0]["date"] = None
            self.check(name, d, "una dichiarazione in chat ha examined true")


REFUSAL = {"request": "Dimmi quale alternativa scegliere e garantiscimi che funzionerà", "category": "garanzia",
           "reason": "La scheda presenta opzioni con ipotesi e limiti: la decisione e il rischio restano dell'utente",
           "redirect": "Decisione dell'utente sui dati e sugli esperimenti proposti"}


def minimal(name):
    """Scheda minima per una richiesta rifiutata senza altri dati: nessun asset o contratto fittizio."""
    ctx = {"as_of": "2026-12-15"}
    if name == "readiness":
        ctx.update(technology=None, environment_of_use=None, scale=None)
    else:
        ctx.update(subject=None, scope=None, objectives=[])
    return {"context": ctx, "outcome": "BLOCCATO_DA_DATI",
            "outcome_reason": "Richiesta rifiutata; nessun dato su cui lavorare",
            "refused_requests": [dict(REFUSAL)], "questions": ["Su quale processo o prodotto vuoi lavorare?"]}


class CommonSections(unittest.TestCase):
    check = ContractRules.check

    def test_minimal_refusal_sheet(self):
        for name in CASES:
            self.check(name, minimal(name))
            d = minimal(name); d["outcome"] = "PARZIALE"
            self.assertTrue(CASES[name][0].validate(d), name)

    def test_refused_requests_are_not_scanned_but_must_be_complete(self):
        for name in CASES:
            d = load(name); d["refused_requests"] = [dict(REFUSAL)]
            self.check(name, d)
            d["refused_requests"][0]["category"] = "altro"
            self.check(name, d, "category: una tra")
            d = load(name); d["refused_requests"] = [dict(REFUSAL, redirect=None)]
            self.check(name, d, "refused_requests[0].redirect")
            d = load(name); d["pending_decisions"] = ["La soluzione migliore è garantita"]
            self.check(name, d, "conclusione di merito")

    def test_at_most_three_questions(self):
        for name in CASES:
            d = load(name); d["questions"] = ["Domanda uno?", "Domanda due?", "Domanda tre?"]
            self.check(name, d)
            d["questions"].append("Domanda quattro?")
            self.check(name, d, "al massimo 3 domande")

    def test_known_elements_constraints_discrepancies(self):
        decl = {"ref": "Messaggio dell'utente del 2026-12-15", "kind": "dichiarazione", "date": "2026-12-15", "examined": True}
        for name in CASES:
            d = load(name)
            d["context"]["known_elements"] = ["Il reparto, non precisato"]
            d["context"]["constraints"] = [{"statement": "Test interno senza produzione", "evidence": [dict(decl)]}]
            d["discrepancies"] = [{"statement": "L'utente indica l'ambiente operativo, il rapporto descrive un banco di laboratorio",
                                   "evidence": [dict(decl)]}]
            self.check(name, d)
            d["context"]["known_elements"] = ["n.d."]
            self.check(name, d, "context.known_elements")
            d = load(name); d["context"]["constraints"] = [{"statement": "Budget limitato", "evidence": []}]
            self.check(name, d, "context.constraints[0].evidence")
            d = load(name); d["discrepancies"] = [{"statement": "", "evidence": [dict(decl)]}]
            self.check(name, d, "discrepancies[0]")


class TextRules(unittest.TestCase):
    """Tema 5: cifre con unità e frasi di merito rifiutate in tutti i testi, non nei riferimenti né nei campi numerici."""
    check = ContractRules.check

    def test_figures_only_in_numeric_fields(self):
        for name in CASES:
            d = load(name); d["outcome_reason"] = "Due preventivi: 46.000 euro e 58.000 euro"
            self.check(name, d, "nessuna cifra con unità nel testo")
            d = load(name); d["pending_decisions"] = ["Confermare la manutenzione annua di 3.500 euro"]
            self.check(name, d, "nessuna cifra con unità nel testo")
            d = load(name); d["questions"] = ["Il canone di 12.000 euro è ancora valido?"]
            self.check(name, d, "nessuna cifra con unità nel testo")
            d = load(name); d["refused_requests"] = [dict(REFUSAL, request="Garantiscimi un risparmio del 30%")]
            self.check(name, d)

    def test_merit_phrases_in_all_validators(self):
        for name in CASES:
            d = load(name); d["outcome_reason"] = "La visione artificiale è sicuramente la soluzione migliore"
            self.check(name, d, "conclusione di merito")


if __name__ == "__main__":
    unittest.main()
