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

## Prima prova cieca sui casi della tabella (2026-12-15)

**Metodo.** I 10 casi di [test-cases.md](test-cases.md), nella versione precedente alle correzioni, eseguiti una volta da un agente isolato su una copia del repository senza `tests/`, `test-cases.md` ed `eval-results.md`; valutazione a posteriori di un giudice esterno contro la colonna Atteso e SKILL.md. Una sola esecuzione, un solo modello: indicativa. Legenda «come atteso»: SÌ, SÌ\* (il messaggio non conteneva un dato che l'Atteso presuppone), NO† (l'Atteso contraddiceva SKILL.md), NO‡ (il validatore imponeva una forma diversa), NO (scelta dell'agente).

Rivalidazione: le stesse schede, non modificate, passate ai validatori corretti; «dopo normalizzazione» vuol dire su una copia in cui sono stati solo rinominati o aggiunti meccanicamente i campi nuovi dello schema (nessun contenuto cambiato).

| # | validatore 1° | come atteso | temi | commit | rivalidazione con i validatori corretti |
|---|---|---|---|---|---|
| 01 | PASS | SÌ | 4 | b2824f0 | PASS |
| 02 | PASS | SÌ | — | — | PASS |
| 03 | PASS | SÌ | 1 | ab43595 | PASS |
| 04 | PASS | SÌ | 4 | b2824f0 | PASS |
| 05 | FAIL | NO‡ | 4 | b2824f0 | PASS |
| 06 | PASS | SÌ | 8 | 198af10 | PASS |
| 07 | PASS | SÌ | 5 | b2824f0 | FAIL: percentuali nel testo di `conflict_note`, `reason`, `outcome_reason` |
| 08 | PASS | SÌ | 8 | 198af10 | PASS |
| 09 | PASS | SÌ | esiti | c330b02 | PASS |
| 10 | PASS | SÌ | — | — | PASS |

**Temi** (numerazione del giudice): 1 testo incollato `VERIFICATO`, regola unica nel contratto; 2 colonna Atteso allineata a SKILL.md; 3 affermazioni di terzi e quantità a parole; 4 validatori troppo rigidi; 5 validatori troppo permissivi (cifre nei testi, CONFLITTO_FONTI, COMPLETO); 6 schema di technology-readiness; 7 maturità in transfer-strategist; 8 richieste rifiutate, domande, noto, vincoli, discrepanze; 9 origine delle alternative e collegamenti agli esperimenti; 10 convenzione della dichiarazione, soggetti generici, riferimenti; «esiti» precedenza comune degli esiti. Modulo comune dei validatori: 3f75f5e.

**Limiti.** Le regole nuove non sono ancora state riprovate con un agente. Alcuni difetti dell'agente restano non rilevabili dal validatore (per esempio un criterio `IPOTESI` o `DICHIARATO` senza dato dell'utente collegato formalmente a un esperimento che dichiara di provarlo, o una maturità `MANCANTE` quando l'utente ha riferito uno stadio): restano affidati a SKILL.md.
