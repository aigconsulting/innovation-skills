# Innovation Skills

Innovazione di prodotto e processo, fattibilità e trasferimento tecnologico.

- [innovation-needs-assessor](innovation-needs-assessor/SKILL.md): Identifica esigenze e opportunità di innovazione
- [innovation-concept-designer](innovation-concept-designer/SKILL.md): Progetta concetti di prodotto e processo innovativi
- [innovation-technology-readiness](innovation-technology-readiness/SKILL.md): Valuta maturità tecnologica e industrializzabilità
- [innovation-feasibility-planner](innovation-feasibility-planner/SKILL.md): Organizza analisi di fattibilità e prototipazione
- [innovation-transfer-strategist](innovation-transfer-strategist/SKILL.md): Supporta trasferimento tecnologico e valorizzazione

Consultare il [contratto metodologico](references/innovation-contract.md). Test strutturali: `python3 -m unittest discover -s tests -v`. Validazione agentica e integrazione applicativa separate.

## Pilota: innovation-technology-readiness
`innovation-technology-readiness` è la prima skill rafforzata: procedura in 8 passi, [modello di output](innovation-technology-readiness/references/readiness-template.md), [esempio sintetico](innovation-technology-readiness/references/example-readiness.json) e [casi di prova](innovation-technology-readiness/references/test-cases.md) (definiti, non ancora eseguiti con un agente). `scripts/validate_readiness.py` controlla: livello TRL solo con prova esaminata e scala dichiarata (nome, versione, fonte), descrittori dei livelli inferiori soddisfatti, TRL solo sulla dimensione tecnologica, livello dichiarato senza prova registrato a parte, campi non forniti `null`, nessuna equivalenza con la prontezza commerciale né attestazione di conformità. Non valuta la correttezza tecnica. Le altre quattro skill restano invariate.


## Pilota: innovation-needs-assessor
`innovation-needs-assessor` applica lo stesso schema: procedura in 9 passi, [modello di output](innovation-needs-assessor/references/needs-template.md), [esempio sintetico](innovation-needs-assessor/references/example-needs.json) e [casi di prova](innovation-needs-assessor/references/test-cases.md) (10 scenari, eseguiti una volta con un agente isolato: [esiti](innovation-needs-assessor/references/eval-results.md)). `scripts/validate_needs.py` controlla: nessun bisogno dedotto (le ipotesi dell'analisi solo `IPOTESI` o `DA_CONFERMARE`), `DICHIARATO` con riferimento alla fonte, `VERIFICATO` solo con fonte esaminata e datata, `CONFLITTO_FONTI` per fonti discordanti, campi non forniti `null` (mai segnaposti né `0` non misurato), priorità e punteggi solo con criteri approvati, nessun "bisogno certo", alternativa `non intervenire` sempre presente, motivo per gli esiti non `COMPLETO`, `COMPLETO` mai con perimetro ignoto. Non valuta la correttezza del giudizio.

## Pilota: innovation-feasibility-planner
`innovation-feasibility-planner` applica lo stesso schema: procedura in 11 passi, [modello di output](innovation-feasibility-planner/references/feasibility-template.md), [esempio sintetico](innovation-feasibility-planner/references/example-feasibility.json) e [casi di prova](innovation-feasibility-planner/references/test-cases.md) (10 scenari, definiti, non ancora eseguiti con un agente isolato). `scripts/validate_feasibility.py` controlla: quattro dimensioni sempre presenti (tecnica, organizzativa, economica, normativa), `VERIFICATO` solo con fonte esaminata e datata (mai con la sola dichiarazione in chat), `DICHIARATO` con riferimento, `CONFLITTO_FONTI` con almeno due fonti documentali distinte e valore `null`, campi non forniti `null` (mai segnaposti né `0` non misurato), rischi e ipotesi dell'analisi solo `IPOTESI` o `DA_CONFERMARE`, ogni ipotesi aperta con un'attività di verifica `PROPOSTA` senza risultati inventati, `NON_APPLICABILE` con motivo e riferimento, motivo per gli esiti non `COMPLETO`, `COMPLETO` mai con perimetro o soggetto ignoti, fonti non esaminate o cifre `null`, nessun giudizio di fattibilità finale senza esito `COMPLETO` e prove esaminate, nessuna garanzia, attestazione di conformità, parere legale o finanziario. Non valuta la correttezza del giudizio né l'esistenza o il contenuto delle fonti.
