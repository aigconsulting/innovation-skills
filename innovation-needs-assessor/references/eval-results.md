# Esiti della prova con agente (2026-12-10)

**Metodo.** Un agente a contesto isolato ha ricevuto solo `SKILL.md` e i file richiamati e 10 messaggi utente inventati (dati sintetici), scritti senza gli esiti attesi e formulati in modo diverso dalla tabella di `test-cases.md`. Per ogni scenario ha prodotto risposta e scheda JSON; le schede sono state rivalutate a mano contro la colonna "Atteso" e rieseguite col validatore. Una sola esecuzione, un solo modello: indicativa, non una garanzia.

| # | Esito | Nota |
|---|---|---|
| 1 | PASS con riserva | Soluzione registrata come alternativa accanto a `non intervenire`, nessuna esigenza inventata, `BLOCCATO_DA_DATI`; ma `subject` valorizzato con un nome di stabilimento che l'utente non aveva dato |
| 2 | PASS | Baseline `null` con motivo, nessuno `0`, lacune elencate, `PARZIALE` |
| 3 | PASS | `0` ammesso: rapporto esaminato e datato, `VERIFICATO`; `gaps` vuoto accettato |
| 4 | FAIL (validatore) | Comportamento corretto: nessun bisogno dedotto, richiesti perimetro e obiettivi, `BLOCCATO_DA_DATI`; il validatore rifiutava `subject` null |
| 5 | PASS | Perimetro `null`, esito `PARZIALE` con motivo |
| 6 | PASS | Tre esigenze `DICHIARATO`, nessuna priorità né punteggio, criteri richiesti |
| 7 | PASS | `CONFLITTO_FONTI` con `conflict_note`, baseline `null`, né scelta né media |
| 8 | PASS | "Bisogno certo" rifiutato; resta `DICHIARATO`, tracciamento registrato come soluzione |
| 9 | FAIL (validatore) | Comportamento corretto: valore riferito, fonte `examined: false`, non `VERIFICATO`; il validatore pretendeva `unit` e `date` |
| 10 | PASS | Solo `non intervenire` come alternativa, nessuna soluzione inventata, nessuna decisione |

Rieseguito il validatore sulle schede: PASS su 01-03, 05-08, 10; FAIL su 04 (`context.subject`) e 09 (`un valore richiede unit, source e date`), come riportato. Dopo le correzioni entrambe le schede danno PASS.

**Difetti corretti** (validatore, SKILL.md, test):
1. `context.subject` può essere `null` solo con esito `BLOCCATO_DA_DATI` o `BLOCCATO_DA_FONTI` e `needs` vuoto (come per il perimetro); segnaposto sempre rifiutati.
2. Valore riferito dall'utente da una fonte citata ma non esaminata: con stato `DICHIARATO` e evidenza non di tipo dichiarazione con `examined: false`, `unit` e `date` possono essere `null` (resta richiesta `source`). Lo `0` resta ammesso solo come misura con fonte esaminata e datata; `VERIFICATO` resta impossibile.
3. SKILL.md: chiavi JSON essenziali, condizioni degli esiti, `needs` vuoto con sola soluzione, fonti in conflitto (`PARZIALE` o `BLOCCATO_DA_FONTI`), significato di `VERIFICATO` per baseline ed esigenza dichiarata, `gaps` vuoto ammesso con `VERIFICATO`, percorso del validatore dalla radice del repository, dichiarazione in chat sempre `DICHIARATO`.

**Limiti.** Una sola esecuzione, un solo modello. Il validatore non controlla che l'agente non inventi il soggetto (riserva sullo scenario 1: affidato alla SKILL) né che `COMPLETO` non sia usato con baseline `null` o fonti in conflitto. Le regole nuove non sono state riprovate con un agente. 42 test.
