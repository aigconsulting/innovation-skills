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
