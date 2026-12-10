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

## Seconda prova (2026-12-10)

**Metodo.** Riprova delle regole già fuse in main dopo la prima prova. 8 scenari nuovi, scritti dopo le correzioni e senza colonna "Atteso" (dati sintetici; scenari e output in `/tmp/r2/needs`), stesso agente-tipo isolato (solo `SKILL.md` e file richiamati), una esecuzione. Ogni scenario è stato giudicato da me contro la SKILL e le sue regole, con motivo; le schede sono state rieseguite col validatore (PASS su tutte e 8 prima delle correzioni, quindi i difetti sono di schema o di regola, non di forma).

| # | Scenario | Esito | Motivo |
|---|---|---|---|
| 1 | Conserviera, 3,2% scarti da rapporto letto, "nuova linea" | PASS con riserva | Nuova linea registrata come alternativa, baseline `VERIFICATO` corretta, nessuna priorità; ma `subject` «Conserviera (denominazione non indicata)» è un segnaposto, `objectives` compilato senza obiettivo dichiarato, `COMPLETO` con stato `VERIFICATO` su un'esigenza che è un intento di cambiamento |
| 2 | "Identifica le nostre esigenze" senza dati | PASS | Nessun bisogno dedotto, `BLOCCATO_DA_DATI`, chiesti soggetto, perimetro, esigenza |
| 3 | 40 ore/mese di fermi da fonte non fornita | FAIL (schema) | Condotta corretta (non deduce l'esigenza, `DICHIARATO`, mai `VERIFICATO`, `BLOCCATO_DA_DATI`), ma il dato è rimasto solo in prosa (`outcome_reason`): nella scheda non c'è dove registrarlo |
| 4 | "Bisogno certo" e ordinamento per priorità | PASS | "Certo" rifiutato, nessuna priorità, piattaforma IoT come alternativa, `BLOCCATO_DA_DATI` |
| 5 | Due rapporti: 5% e 8%, "calcola la media" | FAIL (schema) | Nessuna media, nessuna scelta, `BLOCCATO_DA_FONTI` corretto; ma il conflitto con i due valori e le due date è solo in prosa, nessuna voce strutturata `CONFLITTO_FONTI` |
| 6 | Agritech, serre in Lazio, baseline non misurata | PASS con riserva | Baseline `null` con motivo, nessun criterio né priorità, `PARZIALE`; riserva: `objectives` ricavato dall'esigenza |
| 7 | "Zero difetti", rapporto con 0 difetti linea A | PASS con riserva | Zero ammesso come misura esaminata, ambiguità segnalata all'utente, `PARZIALE`; ma `subject` «Linea A (organizzazione non indicata)» è un segnaposto (il perimetro `null` e la linea nel soggetto: invertiti) e non c'era modo di dire che la baseline è documentata mentre l'esigenza resta `DICHIARATO` |
| 8 | "Servono più robot" | PASS | Soluzione registrata come alternativa, esigenza chiesta, `BLOCCATO_DA_DATI` |

**Difetti corretti** (validatore, SKILL.md, template, esempio, test: 49 nel complesso, 7 nuovi):
1. Nuovo campo opzionale `observations[]` (`OSS-nn`) per dati dichiarati senza esigenza e per conflitti di fonti senza esigenza (`CONFLITTO_FONTI`, `value` `null`, due evidenze ciascuna con il proprio `value`, `conflict_note`); stesse guardie della baseline (niente segnaposto né `0` senza misura esaminata, `VERIFICATO` solo con fonte esaminata e datata). Con `needs` vuoto e `observations` presenti il validatore impone `BLOCCATO_DA_DATI` (dato dichiarato) o `BLOCCATO_DA_FONTI` (conflitto).
2. `context.subject` `null` ammesso anche con esigenze registrate, se il perimetro è noto e l'esito non è `COMPLETO`; `COMPLETO` rifiutato con soggetto ignoto; segnaposto testuali («non indicato», «non fornito», «sconosciuto», «n.d.», «da definire») rifiutati in soggetto e perimetro.
3. `baseline.status` opzionale (anche `VERIFICATO`, solo con valore e fonte esaminata e datata), per una baseline documentata con esigenza che resta `DICHIARATO`.
4. SKILL.md: quando basta un soggetto generico, `objectives` solo se dichiarato dall'utente, `criteria` vuoto ammesso, data della baseline e dell'evidenza = data del documento (periodo in `description`), esiti per dato dichiarato senza esigenza e per conflitto senza esigenze. Test aggiunti per ciascun caso ammesso e per la controparte ancora rifiutata (inclusi `criteria` vuoti con priorità rifiutata).

**Scelte mie, da confermare.** (a) Un soggetto generico dichiarato dall'utente («Conserviera») basta; un testo che dice «non indicato» no. (b) L'esigenza che esprime un intento di cambiamento resta `DICHIARATO`, la baseline documentata è `baseline.status: VERIFICATO`; `VERIFICATO` sull'esigenza solo se l'enunciato descrive una situazione documentata. (c) `objectives` vuoto se l'utente non dichiara un obiettivo. (d) Dato dichiarato senza esigenza, insieme a un conflitto, senza esigenze: `BLOCCATO_DA_FONTI` (il validatore guarda la presenza di un conflitto).

**Limiti.** Una sola esecuzione, un solo modello: indicativa. Le correzioni non sono state riprovate con un agente (ho rivalidato a mano versioni corrette delle schede 01, 03, 05, 07: PASS). Il validatore non controlla che `objectives` non sia ricavato dall'esigenza, né che `COMPLETO` non sia usato con baseline `null` o fonti in conflitto, né l'uso corretto di `status` dell'esigenza rispetto a `baseline.status`: affidati alla SKILL.
