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


if __name__ == "__main__":
    unittest.main()
