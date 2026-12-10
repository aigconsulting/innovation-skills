---
name: innovation-needs-assessor
description: Registra esigenze e opportunità di innovazione dichiarate dall'utente con evidenze, baseline e alternative (incluso non intervenire), senza dedurre bisogni non dichiarati né assegnare priorità non motivate.
---
# Identifica esigenze e opportunità di innovazione

## Scopo
Strutturare le esigenze di innovazione di prodotto e processo che l'utente dichiara, collegandole a baseline, evidenze e alternative, e indicare lacune e decisioni pendenti. Supporto preliminare indipendente dal bando; non decide e non sceglie soluzioni.

## Input
Soggetto (organizzazione, processo o prodotto), perimetro, obiettivi, esigenze dichiarate dall'utente, baseline e prestazioni attuali, fonti con data, vincoli e criteri approvati. Distinguere dati mancanti da zero. Stati ammessi, dal [vocabolario comune](https://github.com/aigconsulting/skills-core/blob/main/status-vocabulary.md): `VERIFICATO`, `DICHIARATO`, `DA_CONFERMARE`, `NON_VERIFICABILE`, `CONFLITTO_FONTI`, `IPOTESI`, `PROPOSTA`, `DECISIONE_APPROVATA`, `MANCANTE`, `NON_APPLICABILE`. Esiti ammessi: `COMPLETO`, `PARZIALE`, `BLOCCATO_DA_DATI`, `BLOCCATO_DA_FONTI`.

## Chiavi JSON essenziali
Esempio completo in [example-needs.json](references/example-needs.json).
- `context`: `subject` (testo; `null` se non fornito, mai inventato né segnaposto), `scope` (testo o `null`), `as_of` (data ISO), `objectives`, `criteria` (elenco di `id`, `text`, `source`, `approved`).
- `outcome` e `outcome_reason` (obbligatorio se l'esito non è `COMPLETO`).
- `needs[]`: `id` (`ESI-nn`), `kind` (`esigenza`, `opportunita`), `statement`, `origin` (`dichiarata_dall_utente`, `ipotesi_analisi`), `status`, `baseline` (`description`, `value`, `unit`, `source`, `date`, `reason`), `evidence[]` (`ref`, `kind`, `date`, `examined`), `gaps`, `conflict_note` (con `CONFLITTO_FONTI`), `criteria_refs` (solo se si assegnano priorità o punteggi).
- `alternatives[]`: `id` (`ALT-nn`), `kind` (`non_intervenire`, `soluzione`, `altro`), `description`, `status`.
- `pending_decisions`: elenco di testi.

## Esiti
- `COMPLETO`: solo se soggetto e perimetro sono noti (non `null`), c'è almeno un'esigenza registrata e il validatore dà PASS. Per scelta della skill, non usarlo se restano baseline `null` o fonti in conflitto (il validatore non lo controlla).
- `PARZIALE`: almeno un'esigenza registrata, con lacune dichiarate (baseline mancante, perimetro ignoto, fonti in conflitto, ipotesi da confermare).
- `BLOCCATO_DA_DATI`: nessuna esigenza registrabile per mancanza di dati (nessuna esigenza dichiarata, o solo una soluzione).
- `BLOCCATO_DA_FONTI`: manca una fonte o un documento necessario, non fornito o non esaminabile, e senza di esso non si registra alcuna esigenza.
- `needs` vuoto è ammesso solo con `BLOCCATO_DA_DATI` o `BLOCCATO_DA_FONTI`; in tal caso `subject` può essere `null` se l'utente non l'ha fornito.

## Procedura
1. **Perimetro.** Registrare soggetto (se non fornito resta `null` e va chiesto, senza inventarlo; `null` solo con esito bloccato e `needs` vuoto), perimetro (processo, unità, utenti coinvolti) e data di riferimento. Se il perimetro non è stato fornito resta `null` e va chiesto; con perimetro ignoto l'esito non può essere `COMPLETO`.
2. **Esigenze dichiarate.** Elencare solo le esigenze che l'utente ha dichiarato, ciascuna con ID `ESI-nn`, formulazione e riferimento alla fonte della dichiarazione (stato `DICHIARATO`). Una dichiarazione dell'utente in chat è un'evidenza di tipo `dichiarazione` con riferimento (messaggio e data) e non è mai `VERIFICATO`. Un bisogno non dichiarato dall'utente non si deduce: se l'analisi ne suggerisce uno, registrarlo come `IPOTESI` con origine `ipotesi_analisi` e chiederne conferma, mai come esigenza dichiarata.
3. **Esigenza e soluzione.** Separare l'esigenza dalla soluzione presunta: se l'utente descrive una soluzione, registrarla come alternativa e chiedere quale problema risolve. Se non c'è nessuna esigenza dichiarata, ma solo una soluzione, `needs` resta vuoto e l'esito è `BLOCCATO_DA_DATI`.
4. **Baseline.** Per ogni esigenza registrare descrizione, valore, unità, fonte e data della situazione attuale. Un dato non fornito resta `null` con motivo, mai un segnaposto né `0`; lo zero è ammesso solo come misura con fonte esaminata e datata. Un valore riferito dall'utente da una fonte citata ma non fornita (evidenza `examined: false`) si registra con stato `DICHIARATO`, `source` che indica la fonte citata e `unit` e `date` `null` se non noti: resta un valore dichiarato, mai `VERIFICATO`.
5. **Evidenze.** Per ciascuna indicare riferimento, tipo (`documento`, `misura`, `intervista`, `dichiarazione`), data se nota e se è stata **esaminata** o solo citata. `VERIFICATO` solo con una fonte esaminata e datata (documento, misura o intervista, non la sola dichiarazione): per una baseline significa che il valore proviene da tale fonte; per un'esigenza dichiarata, che la situazione descritta è documentata da tale fonte, mentre la volontà dell'utente di intervenire resta una dichiarazione. Fonti discordanti sulla stessa esigenza o baseline: stato `CONFLITTO_FONTI` (almeno due evidenze e `conflict_note`), baseline `null` con motivo, senza sceglierne una né fare la media; l'esito è `PARZIALE` se almeno un'esigenza è registrata, altrimenti `BLOCCATO_DA_FONTI`.
6. **Alternative.** Elencare le alternative, sempre inclusa `non intervenire`, con i criteri di confronto solo se approvati dall'utente.
7. **Priorità.** Non assegnare priorità né punteggi se non secondo criteri dichiarati e approvati dall'utente (campo `criteria` del contesto, richiamato con `criteria_refs`). Nessun "bisogno certo": la certezza non è un attributo ammesso.
8. **Lacune e decisioni pendenti.** Per ogni esigenza non `VERIFICATO` elencare le lacune e le evidenze che servirebbero (per una `VERIFICATO` le lacune possono essere un elenco vuoto, o indicare ciò che resta da consolidare); riportare le decisioni che spettano all'utente.
9. **Validare** dalla radice del repository con `python3 scripts/validate_needs.py <scheda.json>` (il percorso è relativo alla radice, non alla cartella della skill; i file `references/...` richiamati sono relativi alla cartella della skill) e riportare l'esito (`COMPLETO`, `PARZIALE`, `BLOCCATO_DA_DATI`, `BLOCCATO_DA_FONTI`) con il motivo (`outcome_reason`, obbligatorio se non `COMPLETO`).

## Output
Scheda come in [needs-template.md](references/needs-template.md), con esempio sintetico in [example-needs.json](references/example-needs.json). Contratto comune: [innovation-contract.md](../references/innovation-contract.md). Casi di prova: [test-cases.md](references/test-cases.md).

## Guardrail
- Non inventare dati, obblighi, risultati, costi o fonti; non dedurre bisogni che l'utente non ha dichiarato.
- Nessuna priorità o punteggio senza criteri dichiarati; nessun "bisogno certo".
- Nessuna decisione, transazione o azione esterna automatica. Distinguere analisi preliminare, proposte e verifiche effettive.

## Stato di maturità
Pilota. I casi di [test-cases.md](references/test-cases.md) sono stati eseguiti una volta con un agente isolato: esiti e correzioni in [eval-results.md](references/eval-results.md). Il validatore controlla forma e coerenza, non la correttezza del giudizio.
