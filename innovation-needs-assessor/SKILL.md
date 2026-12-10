---
name: innovation-needs-assessor
description: Registra esigenze e opportunità di innovazione dichiarate dall'utente con evidenze, baseline e alternative (incluso non intervenire), senza dedurre bisogni non dichiarati né assegnare priorità non motivate.
---
# Identifica esigenze e opportunità di innovazione

## Scopo
Strutturare le esigenze di innovazione di prodotto e processo che l'utente dichiara, collegandole a baseline, evidenze e alternative, e indicare lacune e decisioni pendenti. Supporto preliminare indipendente dal bando; non decide e non sceglie soluzioni.

## Input
Soggetto (organizzazione, processo o prodotto), perimetro, obiettivi, esigenze dichiarate dall'utente, baseline e prestazioni attuali, fonti con data, vincoli e criteri approvati. Distinguere dati mancanti da zero. Stati ammessi, dal [vocabolario comune](https://github.com/aigconsulting/skills-core/blob/main/status-vocabulary.md): `VERIFICATO`, `DICHIARATO`, `DA_CONFERMARE`, `NON_VERIFICABILE`, `CONFLITTO_FONTI`, `IPOTESI`, `PROPOSTA`, `DECISIONE_APPROVATA`, `MANCANTE`, `NON_APPLICABILE`. Esiti ammessi: `COMPLETO`, `PARZIALE`, `BLOCCATO_DA_DATI`, `BLOCCATO_DA_FONTI`.

## Procedura
1. **Perimetro.** Registrare soggetto, perimetro (processo, unità, utenti coinvolti) e data di riferimento. Se il perimetro non è stato fornito resta `null` e va chiesto; con perimetro ignoto l'esito non può essere `COMPLETO`.
2. **Esigenze dichiarate.** Elencare solo le esigenze che l'utente ha dichiarato, ciascuna con ID `ESI-nn`, formulazione e riferimento alla fonte della dichiarazione (stato `DICHIARATO`). Un bisogno non dichiarato dall'utente non si deduce: se l'analisi ne suggerisce uno, registrarlo come `IPOTESI` con origine `ipotesi_analisi` e chiederne conferma, mai come esigenza dichiarata.
3. **Esigenza e soluzione.** Separare l'esigenza dalla soluzione presunta: se l'utente descrive una soluzione, registrarla come alternativa e chiedere quale problema risolve.
4. **Baseline.** Per ogni esigenza registrare descrizione, valore, unità, fonte e data della situazione attuale. Un dato non fornito resta `null` con motivo, mai un segnaposto né `0`; lo zero è ammesso solo come misura con fonte esaminata e datata.
5. **Evidenze.** Per ciascuna indicare riferimento, tipo (`documento`, `misura`, `intervista`, `dichiarazione`), data se nota e se è stata **esaminata** o solo citata. `VERIFICATO` solo con una fonte esaminata e datata. Fonti discordanti sulla stessa esigenza o baseline: stato `CONFLITTO_FONTI`, senza sceglierne una né fare la media.
6. **Alternative.** Elencare le alternative, sempre inclusa `non intervenire`, con i criteri di confronto solo se approvati dall'utente.
7. **Priorità.** Non assegnare priorità né punteggi se non secondo criteri dichiarati e approvati dall'utente (campo `criteria` del contesto, richiamato con `criteria_refs`). Nessun "bisogno certo": la certezza non è un attributo ammesso.
8. **Lacune e decisioni pendenti.** Per ogni esigenza non `VERIFICATO` elencare le lacune e le evidenze che servirebbero; riportare le decisioni che spettano all'utente.
9. **Validare** con `python3 scripts/validate_needs.py <scheda.json>` e riportare l'esito (`COMPLETO`, `PARZIALE`, `BLOCCATO_DA_DATI`, `BLOCCATO_DA_FONTI`) con il motivo (`outcome_reason`, obbligatorio se non `COMPLETO`).

## Output
Scheda come in [needs-template.md](references/needs-template.md), con esempio sintetico in [example-needs.json](references/example-needs.json). Contratto comune: [innovation-contract.md](../references/innovation-contract.md). Casi di prova: [test-cases.md](references/test-cases.md).

## Guardrail
- Non inventare dati, obblighi, risultati, costi o fonti; non dedurre bisogni che l'utente non ha dichiarato.
- Nessuna priorità o punteggio senza criteri dichiarati; nessun "bisogno certo".
- Nessuna decisione, transazione o azione esterna automatica. Distinguere analisi preliminare, proposte e verifiche effettive.

## Stato di maturità
Pilota. I casi di [test-cases.md](references/test-cases.md) sono definiti e non ancora eseguiti con un agente. Il validatore controlla forma e coerenza, non la correttezza del giudizio.
