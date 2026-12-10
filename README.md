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

