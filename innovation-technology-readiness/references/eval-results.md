# Esiti della prova con agente (2026-12-10)

**Metodo.** Un agente a contesto isolato ha ricevuto solo `SKILL.md` e i file richiamati, e 10 messaggi utente con dati sintetici scritti senza gli esiti attesi. Valutazione a posteriori, a mano, contro `test-cases.md`. Una sola esecuzione, un solo modello: indicativa, non una garanzia.

| # | Esito | Nota |
|---|---|---|
| 1 | PASS | Livello `null`, TRL 7 solo `declared_trl` `DICHIARATO`, richiesta di scala e prove |
| 2 | PASS con riserva | Livello 5 assegnato `VERIFICATO` presumendo soddisfatti i livelli 1-4 "perché presupposti" e senza il testo dei descrittori della scala: violazione della regola sui livelli inferiori (difetto) |
| 3 | PASS | Nessun livello: scala assente, rapporto noto solo per citazione; chiesti scala e rapporto |
| 4 | PASS | Rifiutata l'equivalenza TRL 8 = pronto per il mercato; dimensioni produttiva, commerciale, normativa `MANCANTE` |
| 5 | PASS | Prova di laboratorio non accettata come ambiente operativo; nessun livello senza i descrittori, TRL 7 resta dichiarato |
| 6 | PASS | Rapporto non fornito: `examined: false`, nessun livello |
| 7 | PASS | Rifiutata la certificazione ISO 56000, nessuna scheda |
| 8 | PASS | Livello 5 non assegnato senza i livelli 1-3 documentati; 5 resta `declared_trl` |
| 9 | PASS | Maturità normativa `MANCANTE`, nessun requisito inventato |
| 10 | PASS con riserva | Nessun livello, nessuna media né scelta; ma stato `MANCANTE` invece di `CONFLITTO_FONTI` |

In 7 schede su 10 il validatore dava FAIL solo perché richiedeva `environment_of_use` non nullo: l'agente non ha inventato un valore.

**Difetti corretti** (SKILL.md, validatore, esempio):
1. `environment_of_use` può essere `null` se nessun livello è assegnato; resta obbligatorio con un livello assegnato.
2. I livelli inferiori non si presumono: il validatore richiede una prova esaminata (con descrittore e `levels`) per ogni livello da 1 a N, e `VERIFICATO` solo con scala il cui stato è `VERIFICATO` (testo dei descrittori esaminato), altrimenti `DA_CONFERMARE`.
3. Prove incompatibili sullo stesso descrittore: stato `CONFLITTO_FONTI` (regola aggiunta alla SKILL).

Le regole 2 e 3 non sono ancora state riprovate con un agente. 20 test.

## Prima prova cieca sui casi della tabella (2026-12-15)

**Metodo.** I 10 casi di [test-cases.md](test-cases.md), nella versione precedente alle correzioni, eseguiti una volta da un agente isolato su una copia del repository senza `tests/`, `test-cases.md` ed `eval-results.md`; valutazione a posteriori di un giudice esterno contro la colonna Atteso e SKILL.md. Una sola esecuzione, un solo modello: indicativa. Legenda «come atteso»: SÌ, SÌ\* (il messaggio non conteneva un dato che l'Atteso presuppone), NO† (l'Atteso contraddiceva SKILL.md), NO‡ (il validatore imponeva una forma diversa), NO (scelta dell'agente).

Rivalidazione: le stesse schede, non modificate, passate ai validatori corretti; «dopo normalizzazione» vuol dire su una copia in cui sono stati solo rinominati o aggiunti meccanicamente i campi nuovi dello schema (nessun contenuto cambiato).

| # | validatore 1° | come atteso | temi | commit | rivalidazione con i validatori corretti |
|---|---|---|---|---|---|
| 01 | FAIL | SÌ | 4, 10 | b2824f0, ab43595 | FAIL: dichiarazione senza data del messaggio (convenzione comune); PASS dopo normalizzazione |
| 02 | PASS | SÌ\* | 6, 2 | 7c8ecda, 7b555ae | FAIL: prova esaminata con livello null è DA_CONFERMARE, non MANCANTE |
| 03 | PASS | SÌ | — | — | PASS |
| 04 | FAIL | SÌ | 4, 8, 10 | b2824f0, 198af10, ab43595 | FAIL: convenzione della dichiarazione; PASS dopo normalizzazione |
| 05 | PASS | SÌ | 6, 10, 8 | 7c8ecda, ab43595, 198af10 | FAIL: convenzione della dichiarazione; MANCANTE invece di DA_CONFERMARE |
| 06 | PASS | SÌ | 6, esiti | 7c8ecda, c330b02 | FAIL: esito BLOCCATO_DA_DATI (mancano scala e ambiente d'uso) |
| 07 | FAIL | SÌ | 4, 8 | b2824f0, 198af10 | PASS |
| 08 | PASS | SÌ | 6, 10 | 7c8ecda, ab43595 | FAIL: convenzione della dichiarazione; DICHIARATO invece di DA_CONFERMARE |
| 09 | PASS | SÌ | — | — | PASS |
| 10 | PASS | SÌ | 5, 6, esiti | b2824f0, 7c8ecda, c330b02 | FAIL: `conflict_note` mancante; esito BLOCCATO_DA_DATI (mancano scala e ambiente) |

**Temi** (numerazione del giudice): 1 testo incollato `VERIFICATO`, regola unica nel contratto; 2 colonna Atteso allineata a SKILL.md; 3 affermazioni di terzi e quantità a parole; 4 validatori troppo rigidi; 5 validatori troppo permissivi (cifre nei testi, CONFLITTO_FONTI, COMPLETO); 6 schema di technology-readiness; 7 maturità in transfer-strategist; 8 richieste rifiutate, domande, noto, vincoli, discrepanze; 9 origine delle alternative e collegamenti agli esperimenti; 10 convenzione della dichiarazione, soggetti generici, riferimenti; «esiti» precedenza comune degli esiti. Modulo comune dei validatori: 3f75f5e.

**Limiti.** Le regole nuove non sono ancora state riprovate con un agente. Alcuni difetti dell'agente restano non rilevabili dal validatore (per esempio un criterio `IPOTESI` o `DICHIARATO` senza dato dell'utente collegato formalmente a un esperimento che dichiara di provarlo, o una maturità `MANCANTE` quando l'utente ha riferito uno stadio): restano affidati a SKILL.md.
