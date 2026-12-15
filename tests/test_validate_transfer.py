import copy
import json
import pathlib
import unittest

from scripts.validate_transfer import validate, STATUSES, OUTCOMES

ROOT = pathlib.Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "innovation-transfer-strategist" / "references" / "example-transfer.json"


def sample():
    return copy.deepcopy(json.loads(EXAMPLE.read_text(encoding="utf-8")))


def proof(ref="Documento demo", date="2026-02-20", kind="documento", **kw):
    e = {"ref": ref, "kind": kind, "date": date, "examined": True}
    e.update(kw)
    return e


def opt(doc, mode):
    return next(o for o in doc["options"] if o["mode"] == mode)


def complete():
    """Scheda COMPLETO valida: tecnologia, maturità e fabbisogni noti, modalità senza dati aperti."""
    d = sample()
    d["outcome"] = "COMPLETO"; d.pop("outcome_reason")
    d["technology"]["maturity"].update(status="DICHIARATO", level_label="TRL 5", declared_stage=None,
                                       scale_name="Scala TRL indicata nel rapporto demo", scale_version=None, scale_source=None,
                                       evidence=[proof("Rapporto di prova demo")], reason="Livello riportato dal rapporto di prova")
    d["needs"][0].update(status="VERIFICATO", evidence=[proof("Documento fabbisogni demo")])
    for o in d["options"]:
        o.update(status="DICHIARATO", summary=f"Sintesi {o['mode']}", reason=None, gaps=["Documento che confermi la dichiarazione"], prerequisites=[],
                 evidence=[proof("Messaggio utente 2026-03-02", "2026-03-02", kind="dichiarazione")])
    d["verification_activities"] = []
    d["gaps"] = []
    return d


class ValidateTransfer(unittest.TestCase):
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
        d = sample(); opt(d, "acquisto")["status"] = "INVENTATO"
        self.bad(d, "acquisto.status")

    def test_five_modes_once(self):
        d = sample(); d["options"].pop(1)
        self.bad(d, "manca la modalità acquisto")
        d = sample(); d["options"].append(copy.deepcopy(d["options"][0]))
        self.bad(d, "duplicata")
        d = sample(); d["options"][0]["mode"] = "regalo"
        self.bad(d, "non ammessa")

    def test_non_intervenire_never_not_applicable(self):
        d = sample(); o = opt(d, "non_intervenire")
        o.update(status="NON_APPLICABILE", summary=None, reason="Dichiarato dall'utente", gaps=[])
        self.bad(d, "mai NON_APPLICABILE")

    def test_non_applicabile_needs_reference(self):
        d = sample(); o = opt(d, "acquisto")
        o.update(status="NON_APPLICABILE", reason="Non pertinente, dichiarato dall'utente", gaps=[], sources_to_consult=[])
        self.bad(d, "NON_APPLICABILE richiede")
        o["evidence"] = [proof("Messaggio utente", "2026-03-02", kind="dichiarazione")]
        self.assertEqual(validate(d), [])

    def test_verificato_needs_examined_dated_source(self):
        d = sample(); d["technology"]["evidence"][0]["examined"] = False
        self.bad(d, "VERIFICATO richiede")
        d = sample(); d["technology"]["evidence"][0]["date"] = None
        self.bad(d, "VERIFICATO richiede")

    def test_chat_declaration_never_verifies(self):
        d = sample(); d["technology"]["evidence"] = [proof("Messaggio", kind="dichiarazione")]
        self.bad(d, "una dichiarazione in chat non basta")
        d["technology"]["status"] = "DICHIARATO"
        d["technology"]["gaps"] = ["Documento tecnico"]
        self.assertEqual(validate(d), [])

    def test_dichiarato_needs_reference(self):
        d = sample(); d["needs"][0]["evidence"] = []
        self.bad(d, "DICHIARATO richiede il riferimento")

    def test_needs_not_deduced(self):
        d = sample(); d["needs"][0]["origin"] = "ipotesi_analisi"
        self.bad(d, "FAB-01.origin")

    def test_maturity_level_needs_scale_and_proof(self):
        d = complete(); d["technology"]["maturity"]["scale_name"] = None
        self.bad(d, "richiede la scala")
        d = complete(); d["technology"]["maturity"].update(status="IPOTESI")
        self.bad(d, "un livello solo con stato VERIFICATO")
        d = sample(); d["technology"]["maturity"].update(status="MANCANTE", declared_stage=None, evidence=[], reason="Nessun dato")
        d["technology"]["gaps"] = ["Prova di maturità"]
        self.assertEqual(validate(d), [])

    # Tema 7 e tema 2 (TS 02): livello riportato = DICHIARATO; VERIFICATO solo con scheda TR; stadio senza scala
    def test_reported_level_is_declared_verified_needs_readiness_sheet(self):
        d = complete(); m = d["technology"]["maturity"]
        m["status"] = "VERIFICATO"
        self.bad(d, "VERIFICATO solo con livello, scala completa")
        m.update(scale_name="Scala TRL dell'organizzazione demo", scale_version="2.0", scale_source="Documento interno demo")
        self.bad(d, "readiness_ref")
        m["readiness_ref"] = "Scheda innovation-technology-readiness del 2026-03-01, TRL-01"
        self.assertEqual(validate(d), [])
        m["scale"] = "Scala TRL"
        self.bad(d, "sostituito da scale_name")

    def test_declared_stage_without_scale(self):
        d = sample(); m = d["technology"]["maturity"]
        self.assertIsNone(m["level_label"]); self.assertEqual(m["status"], "DICHIARATO")
        m["declared_stage"] = None
        self.bad(d, "lo stadio riferito in declared_stage")
        d = sample(); d["technology"]["maturity"]["status"] = "MANCANTE"
        self.bad(d, "MANCANTE solo senza alcuna informazione")

    def test_conflitto_fonti_two_distinct_documents(self):
        d = sample(); o = opt(d, "acquisto")
        o.update(status="DA_CONFERMARE", summary="Costi da confermare", reason="Preventivi discordanti", gaps=["Preventivo definitivo"],
                 figures=[{"id": "FIG-01", "description": "Costo del sistema", "status": "CONFLITTO_FONTI", "value": None,
                           "unit": None, "source": None, "date": None, "reason": "Due preventivi discordanti",
                           "conflict_note": "Preventivi A e B differiscono",
                           "evidence": [proof("Preventivo A", value=100), proof("Preventivo B", value=120)]}])
        self.assertEqual(validate(d), [])
        f = o["figures"][0]
        f["evidence"][1]["ref"] = "Preventivo A"
        self.bad(d, "due fonti documentali distinte")
        f["evidence"][1] = proof("Messaggio", kind="dichiarazione")
        self.bad(d, "due fonti documentali distinte")
        f["evidence"] = [proof("Preventivo A", value=100), proof("Preventivo B", value=120)]
        f["value"] = 110
        self.bad(d, "valore è null")

    def test_null_with_reason_no_placeholders(self):
        d = sample(); opt(d, "acquisto")["reason"] = None
        self.bad(d, "acquisto.reason")
        d = sample(); opt(d, "acquisto")["reason"] = "n.d."
        self.bad(d, "acquisto.reason")
        d = sample(); d["context"]["scope"] = "non fornito"
        self.bad(d, "context.scope")
        d = sample(); d["context"]["scope"] = "Costi non forniti dall'ente, perimetro limitato al reparto stampi"
        self.assertEqual(validate(d), [])
        d = sample(); d["gaps"] = ["TBD"]
        self.bad(d, "gaps")

    def test_partial_dates_only_for_unexamined(self):
        d = sample(); d["needs"][0]["evidence"][0].update(kind="documento", date="2026-03", examined=False)
        self.assertEqual(validate(d), [])
        d["needs"][0]["evidence"][0].update(examined=True)
        self.bad(d, "AAAA-MM o AAAA solo per una fonte citata")

    def test_figures_not_in_descriptive_fields(self):
        d = sample(); opt(d, "acquisto")["summary"] = "Sistema da 40000 euro"
        d["options"][1]["status"] = "IPOTESI"
        self.bad(d, "nessuna cifra con unità")

    def test_open_prerequisite_needs_verification(self):
        d = sample(); opt(d, "sviluppo_interno")["prerequisites"][0]["verification_refs"] = []
        self.bad(d, "verification_refs")
        d = sample(); opt(d, "sviluppo_interno")["prerequisites"][0]["verification_refs"] = ["VER-09"]
        self.bad(d, "VER-09 non esiste")

    def test_prerequisite_from_analysis_not_data(self):
        d = sample(); opt(d, "sviluppo_interno")["prerequisites"][0]["status"] = "DICHIARATO"
        self.bad(d, "solo IPOTESI o DA_CONFERMARE")

    def test_verification_activities_proposals_without_results(self):
        d = sample(); d["verification_activities"][0]["status"] = "RIUSCITA"
        self.bad(d, "VER-01.status")
        d = sample(); d["verification_activities"][0]["risultato"] = "ok"
        self.bad(d, "campo non ammesso")
        d = sample(); d["verification_activities"][0]["status"] = "DECISIONE_APPROVATA"
        self.bad(d, "approval")
        d["verification_activities"][0]["approval"] = {"ref": "Messaggio utente", "date": "2026-03-03"}
        self.assertEqual(validate(d), [])
        d = sample(); d["verification_activities"][0]["target_refs"] = ["PRE-09"]
        self.bad(d, "PRE-09 non esiste")

    def test_partner_profiles_no_names_or_contacts(self):
        for key in ("name", "nome", "contatto", "email", "telefono", "disponibilita", "url"):
            d = sample(); d["partner_profiles"][0][key] = "x"
            self.bad(d, "campo non ammesso")
        d = sample(); d["partner_profiles"][0]["capabilities_sought"].append("Scrivere a ricerca@ente.example")
        self.bad(d, "nessun contatto")
        d = sample(); d["partner_profiles"][0]["capabilities_sought"].append("Vedere https://ente.example")
        self.bad(d, "nessun contatto")
        d = sample(); d["partner_profiles"][0]["status"] = "VERIFICATO"
        self.bad(d, "PRF-01.status")
        d = sample(); d["partner_profiles"][0]["option_refs"] = ["OPT-09"]
        self.bad(d, "OPT-09 non esiste")
        d = sample(); d["partner_profiles"][0]["capabilities_sought"] = []
        self.bad(d, "capabilities_sought")

    def test_no_ip_assessment(self):
        for key in ("brevettabilita", "patentability", "titolarita", "proprieta", "ownership", "freedom_to_operate"):
            d = sample(); d["technology"][key] = "x"
            self.bad(d, "campo non ammesso")
        for txt in ("La tecnologia è brevettabile", "I risultati sono di proprietà dell'ente", "La titolarità spetta all'ente",
                    "La proprietà dei risultati appartiene al reparto", "Il prodotto è libero da diritti di terzi"):
            d = sample(); d["ip_referral"].append(txt)
            self.bad(d, "contenuto non ammesso")
        d = sample(); d["ip_referral"].append("Verificare la brevettabilità e la titolarità dei risultati con intellectual-property-skills")
        self.assertEqual(validate(d), [])

    def test_ip_referral_required_with_licence_or_collaboration(self):
        d = sample(); d["ip_referral"] = []
        self.bad(d, "ip_referral")
        d = sample(); d["ip_referral"] = []
        for m in ("collaborazione", "licenza"):
            opt(d, m).update(status="MANCANTE", summary=None, evidence=[], prerequisites=[])
        d["verification_activities"].pop(1)
        self.assertEqual([e for e in validate(d) if "ip_referral" in e], [])

    def test_no_choice_score_or_merit_text(self):
        for key in ("recommended", "score", "ranking", "opzione_scelta", "roi", "garanzia"):
            d = sample(); d["options"][0][key] = "x"
            self.bad(d, "campo non ammesso")
        for txt in ("Si raccomanda la licenza", "La licenza è la soluzione migliore", "Funzionerà sicuramente", "Garantiamo l'esito"):
            d = sample(); opt(d, "licenza").update(status="IPOTESI", summary=txt, reason="Ipotesi", gaps=["Condizioni"])
            self.bad(d, "conclusione di merito")

    def test_outcome_reason_required(self):
        d = sample(); d.pop("outcome_reason")
        self.bad(d, "outcome_reason")

    def _empty(self):
        d = {"context": {"subject": None, "scope": None, "as_of": "2026-03-02", "objectives": []},
             "outcome": "BLOCCATO_DA_DATI", "outcome_reason": "Nessun dato fornito",
             "technology": {"description": None, "status": "MANCANTE", "reason": "Tecnologia non descritta", "evidence": [], "gaps": ["Scheda tecnica"]},
             "needs": [], "partner_profiles": [], "verification_activities": [], "ip_referral": [],
             "options": [{"id": f"OPT-0{i + 1}", "mode": m, "status": "MANCANTE", "summary": None, "reason": "Nessun dato fornito",
                          "evidence": [], "figures": [], "risks": [], "prerequisites": [], "hypotheses": [],
                          "gaps": ["Dati"], "sources_to_consult": []}
                         for i, m in enumerate(("sviluppo_interno", "acquisto", "collaborazione", "licenza", "non_intervenire"))],
             "gaps": ["Tecnologia, fabbisogni, perimetro"], "pending_decisions": ["Fornire soggetto e perimetro"]}
        return d

    def test_no_data_blocked(self):
        d = self._empty()
        self.assertEqual(validate(d), [])
        d["outcome"] = "PARZIALE"
        self.bad(d, "BLOCCATO_DA_DATI")
        d = self._empty(); d["outcome"] = "BLOCCATO_DA_FONTI"
        self.bad(d, "BLOCCATO_DA_DATI")
        d = self._empty(); d["partner_profiles"] = [{"id": "PRF-01", "profile_type": "Ente di ricerca", "capabilities_sought": ["Validazione"], "status": "PROPOSTA"}]
        self.bad(d, "senza dati registrati non si propongono")

    def test_blocked_from_sources(self):
        d = self._empty()
        d["outcome"] = "BLOCCATO_DA_FONTI"; d["outcome_reason"] = "Scheda tecnica citata ma non fornita"
        d["technology"].update(status="NON_VERIFICABILE", reason="Documento citato, non fornito",
                               evidence=[proof("Scheda tecnica citata dall'utente", None, examined=False)])
        # precedenza: senza fabbisogni (dato che l'utente può dare) l'esito è BLOCCATO_DA_DATI
        self.bad(d, "senza risultati l'esito è BLOCCATO_DA_DATI")
        d["needs"] = [{"id": "FAB-01", "statement": "Fabbisogno descritto nella richiesta del reparto citata",
                       "origin": "da_documento", "status": "NON_VERIFICABILE",
                       "evidence": [proof("Richiesta del reparto citata dall'utente", None, examined=False)]}]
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
        d = complete(); d["technology"]["maturity"].update(status="DICHIARATO", evidence=[proof("Messaggio", kind="dichiarazione")])
        self.assertEqual(validate(d), [])
        d["technology"]["maturity"].update(level_label=None, scale_name=None, status="MANCANTE", evidence=[], reason="Nessun dato")
        self.bad(d, "maturità assente")
        d = complete(); d["needs"][0]["status"] = "DA_CONFERMARE"
        self.bad(d, "fabbisogni assenti o non VERIFICATO/DICHIARATO")
        d = complete(); opt(d, "acquisto").update(status="MANCANTE", summary=None, evidence=[], reason="Nessun dato", gaps=["Offerte"])
        self.bad(d, "modalità acquisto in stato MANCANTE")
        d = complete(); d["needs"][0]["evidence"].append(proof("Documento citato", None, examined=False))
        self.bad(d, "fonti non esaminate")
        d = complete()
        opt(d, "acquisto")["figures"] = [{"id": "FIG-01", "description": "Costo", "status": "DA_CONFERMARE", "value": None, "unit": None,
                                          "source": None, "date": None, "reason": "Non fornito", "evidence": []}]
        self.bad(d, "cifre essenziali null")

    def test_non_json_root_rejected(self):
        self.assertEqual(validate([]), ["radice: deve essere un oggetto"])


    # Precedenza degli esiti e lacune che impediscono COMPLETO
    def test_completo_facts_verified_and_prerequisites_closed(self):
        d = complete(); d["technology"].update(status="DICHIARATO",
                                                evidence=[proof("Messaggio utente 2026-03-02", "2026-03-02", kind="dichiarazione")])
        self.bad(d, "richiede la tecnologia VERIFICATO")
        d = complete(); d["gaps"] = ["Costi di esercizio"]
        self.bad(d, "lacune aperte")
        d = complete(); o = opt(d, "sviluppo_interno")
        o["prerequisites"] = [{"id": "PRE-01", "statement": "Competenze interne", "origin": "ipotesi_analisi",
                               "status": "DA_CONFERMARE", "evidence": [], "verification_refs": ["VER-01"]}]
        d["verification_activities"] = [{"id": "VER-01", "description": "Ricognizione delle competenze", "method": None,
                                         "sample": None, "baseline": None, "acceptance_criteria": None,
                                         "target_refs": ["PRE-01"], "option_ref": o["id"], "status": "PROPOSTA"}]
        self.bad(d, "prerequisiti MANCANTE, DA_CONFERMARE")
        o["prerequisites"][0]["status"] = "IPOTESI"
        self.assertEqual(validate(d), [])


    # Tema 3: disponibilità riferita da terzi: testo DICHIARATO, prerequisito DA_CONFERMARE con verifica
    def test_third_party_exclusivity(self):
        d = sample(); o = opt(d, "licenza")
        tp = {"ref": "Messaggio dell'utente del 2026-03-02", "kind": "dichiarazione", "date": "2026-03-02",
              "examined": True, "third_party": "responsabile R&S"}
        o.update(status="DICHIARATO", summary="Il responsabile R&S riferisce che il fornitore offrirebbe l'esclusiva",
                 reason=None, evidence=[tp],
                 prerequisites=[{"id": "PRE-09", "statement": "Il fornitore concede l'esclusiva", "origin": "dichiarata_dall_utente",
                                 "status": "DA_CONFERMARE", "evidence": [tp], "verification_refs": ["VER-01"]}])
        self.assertEqual(validate(d), [])
        o["prerequisites"][0]["status"] = "VERIFICATO"
        self.bad(d, "VERIFICATO richiede una fonte esaminata")
        o["prerequisites"][0]["status"] = "DA_CONFERMARE"
        o["figures"] = [{"id": "FIG-09", "description": "Canone dell'esclusiva secondo il responsabile R&S", "status": "DICHIARATO",
                         "value": 10000, "unit": "euro/anno", "source": "Responsabile R&S", "date": "2026-03-02",
                         "reason": None, "evidence": [tp]}]
        self.bad(d, "non diventa una cifra")

    def test_threshold_needs_source(self):
        d = sample(); d["verification_activities"][0]["acceptance_criteria"] = {
            "text": "Competenze sufficienti", "metric": "Persone formate", "threshold": 2, "unit": "persone", "status": "PROPOSTA"}
        self.bad(d, "threshold_source")
        d["verification_activities"][0]["acceptance_criteria"]["threshold_source"] = "Messaggio dell'utente del 2026-03-02"
        self.assertEqual(validate(d), [])


    # Tema 9: una modalità MANCANTE non porta voci dell'analisi
    def test_missing_mode_without_analysis_items(self):
        d = sample()
        o = next(x for x in d["options"] if x["mode"] == "acquisto")
        pre = {"id": "PRE-09", "statement": "Disponibilità di un fornitore da accertare", "origin": "ipotesi_analisi",
               "status": "IPOTESI", "evidence": [], "verification_refs": ["VER-01"]}
        o["prerequisites"] = [pre]
        self.bad(d, "con la modalità MANCANTE solo reason, gaps e sources_to_consult")
        d = sample(); o = next(x for x in d["options"] if x["mode"] == "acquisto")
        o["risks"] = [{"id": "RSK-09", "statement": "Dipendenza da un unico fornitore", "origin": "ipotesi_analisi",
                       "status": "IPOTESI", "evidence": [], "mitigation_proposal": None}]
        self.bad(d, "nessuna voce dell'analisi")
        d = sample(); o = next(x for x in d["options"] if x["mode"] == "acquisto")
        o["risks"] = [{"id": "RSK-09", "statement": "Dipendenza da un unico fornitore", "origin": "dichiarata_dall_utente",
                       "status": "DICHIARATO", "mitigation_proposal": None,
                       "evidence": [{"ref": "Messaggio utente", "kind": "dichiarazione", "date": "2026-03-02", "examined": True}]}]
        self.assertEqual(validate(d), [])


if __name__ == "__main__":
    unittest.main()
