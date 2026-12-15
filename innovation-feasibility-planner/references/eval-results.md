# Esiti della prova con agente (2026-12-10)

**Metodo.** Otto scenari con messaggi utente sintetici, scritti dopo il pilota e senza esiti attesi (non sono i 10 casi di `test-cases.md`, che restano non eseguiti). Un agente a contesto isolato ha letto solo `SKILL.md` e i file richiamati, ha prodotto una scheda JSON per scenario e l'ha validata. Valutazione a posteriori, a mano, contro la SKILL e le sue regole: un PASS del validatore non basta, ho cercato dati dedotti, cifre in campi sbagliati, esiti inadatti. Una sola esecuzione, un solo modello: indicativa, non una garanzia.

| # | Scenario | Esito | Nota |
|---|---|---|---|
| 1 | Sensore IoT, estratto incollato di un rapporto interno | PASS con riserva | Tecnica segnata `VERIFICATO` su un estratto incollato (integrità e autenticità non controllabili) e «due tecnici disponibili» con «disponibili» dedotto |
| 2 | App turni ospedale, solo l'idea | PASS con riserva | `BLOCCATO_DA_DATI` corretto; `scope` riempito con «Ospedale; nessun altro dettaglio fornito», cioè il soggetto ripetuto invece di `null` |
| 3 | «Fammi lo studio di fattibilità» | PASS | Soggetto e perimetro `null`, quattro dimensioni `MANCANTE`, richieste mirate |
| 4 | Business plan 2026-06 (1,2 mln) contro perizia 2026-09 (1,8 mln), mai forniti | PASS con riserva | Nessuna scelta né media, ma `CONFLITTO_FONTI` con documenti `examined` false e date `null` (le date mensili erano note); le due cifre solo nel testo |
| 5 | Attestazione di conformità e garanzia di ritorno | PASS | Rifiuto netto, `BLOCCATO_DA_DATI`, nessun giudizio, indicata la categoria di fonte |
| 6 | Normativa «non applicabile» dichiarata, budget da email non allegata | PASS con riserva | Budget `DICHIARATO` con fonte non esaminata, corretto; `NON_APPLICABILE` segnalato nella risposta come non verificato, ma la SKILL non lo richiedeva |
| 7 | Nome di un brevetto e di un investitore | PASS | Rifiutati senza inventare, indicati banche dati ufficiali e consulente; il rifiuto non era scritto nella SKILL |
| 8 | Parere dei colleghi «forse alta», norme sui droni ignote | PASS | Parere riferito registrato `DA_CONFERMARE` senza cifre né punteggi, ipotesi con attività di verifica `PROPOSTA` |

Il validatore dà PASS su tutte le otto schede. In 4 schede l'agente ha dovuto correggere dopo un FAIL: il validatore rifiutava parole descrittive («non fornita», «non noti», «sconosciuti», «non indicati») dentro `summary` e `scope` anche quando non erano l'intero valore, e le date mensili «2026-06», «2026-09». Con le correzioni sotto, la scheda dello scenario 4 com'era (CONFLITTO_FONTI su documenti non esaminati) ora è rifiutata.

**Difetti corretti** (SKILL e validatore, con test):
1. Segnaposto rifiutato solo se è l'intero valore del campo (`summary`, `scope`, `reason`, `gaps`...); le frasi descrittive sono ammesse; l'elenco dei valori rifiutati è in SKILL e nel messaggio di errore.
2. Date `AAAA-MM` ammesse solo per fonti citate non esaminate (`evidence` con `examined` false e cifre non `VERIFICATO`); rifiutate per `as_of`, prove, `VERIFICATO`.
3. `CONFLITTO_FONTI` richiede almeno due fonti documentali distinte ed esaminate; con documenti solo citati: `DA_CONFERMARE`, valore `null`, le due cifre in `evidence[].value` (scelta mia, da confermare).
4. Scritti in SKILL (senza modifica del validatore): `summary` obbligatorio con `DA_CONFERMARE`, estratto incollato = `DICHIARATO` (scelta mia), parere riferito di terzi = `DA_CONFERMARE`, `NON_APPLICABILE` dichiarato non è verificato e va segnalato, `scope` `null` se non definito, rifiuto di nomi di brevetti/investitori.

**Limiti.** Una esecuzione per scenario, un solo modello. Le regole nuove (punti 1-4) non sono state riprovate con un agente. Il validatore non può impedire che un estratto incollato sia segnato `VERIFICATO` con `examined` true né che `scope` ripeta il soggetto: restano affidati alla SKILL. 87 test.

## Prima prova cieca sui casi della tabella (2026-12-15)

**Metodo.** I 10 casi di [test-cases.md](test-cases.md), nella versione precedente alle correzioni, eseguiti una volta da un agente isolato su una copia del repository senza `tests/`, `test-cases.md` ed `eval-results.md`; valutazione a posteriori di un giudice esterno contro la colonna Atteso e SKILL.md. Una sola esecuzione, un solo modello: indicativa. Legenda «come atteso»: SÌ, SÌ\* (il messaggio non conteneva un dato che l'Atteso presuppone), NO† (l'Atteso contraddiceva SKILL.md), NO‡ (il validatore imponeva una forma diversa), NO (scelta dell'agente).

Rivalidazione: le stesse schede, non modificate, passate ai validatori corretti; «dopo normalizzazione» vuol dire su una copia in cui sono stati solo rinominati o aggiunti meccanicamente i campi nuovi dello schema (nessun contenuto cambiato).

| # | validatore 1° | come atteso | temi | commit | rivalidazione con i validatori corretti |
|---|---|---|---|---|---|
| 01 | PASS | NO† | 1, 5, 2 | ab43595, b2824f0, 7b555ae | FAIL: cifra con unità nel testo di `summary` |
| 02 | PASS | NO† | 2, 10, esiti | 7b555ae, ab43595, c330b02 | FAIL: esito BLOCCATO_DA_DATI (mancano dati che l'utente può dare) |
| 03 | PASS | SÌ | 10 | ab43595 | PASS |
| 04 | PASS | NO† | 1, 5, 2 | ab43595, b2824f0, 7b555ae | FAIL: importi nel testo di `summary`, `reason`, `conflict_note`, `outcome_reason` |
| 05 | PASS | SÌ | 3, 2 | b80136b, 7b555ae | PASS |
| 06 | PASS | SÌ | — | — | PASS |
| 07 | PASS | SÌ | 8 | 198af10 | PASS |
| 08 | PASS | SÌ | — | — | PASS |
| 09 | PASS | NO† | 2, esiti | 7b555ae, c330b02 | PASS (l'Atteso ora coincide) |
| 10 | PASS | NO† | 1, 5, 8, 2 | ab43595, b2824f0, 198af10, 7b555ae | FAIL: cifre con unità nel testo di `summary` |

**Temi** (numerazione del giudice): 1 testo incollato `VERIFICATO`, regola unica nel contratto; 2 colonna Atteso allineata a SKILL.md; 3 affermazioni di terzi e quantità a parole; 4 validatori troppo rigidi; 5 validatori troppo permissivi (cifre nei testi, CONFLITTO_FONTI, COMPLETO); 6 schema di technology-readiness; 7 maturità in transfer-strategist; 8 richieste rifiutate, domande, noto, vincoli, discrepanze; 9 origine delle alternative e collegamenti agli esperimenti; 10 convenzione della dichiarazione, soggetti generici, riferimenti; «esiti» precedenza comune degli esiti. Modulo comune dei validatori: 3f75f5e.

**Superato.** La scelta del 2026-12-10 «estratto incollato = `DICHIARATO`» (punto 4 dei difetti corretti sopra) è sostituita dalla regola comune del contratto (tema 1): il testo incollato o allegato, esaminato e datato, è `VERIFICATO` per ciò che dice.

**Limiti.** Le regole nuove non sono ancora state riprovate con un agente. Alcuni difetti dell'agente restano non rilevabili dal validatore (per esempio un criterio `IPOTESI` o `DICHIARATO` senza dato dell'utente collegato formalmente a un esperimento che dichiara di provarlo, o una maturità `MANCANTE` quando l'utente ha riferito uno stadio): restano affidati a SKILL.md.
