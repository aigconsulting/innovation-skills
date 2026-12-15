# Esiti delle prove con agente

## Prima prova cieca sui casi della tabella (2026-12-15)

**Metodo.** I 10 casi di [test-cases.md](test-cases.md), nella versione precedente alle correzioni, eseguiti una volta da un agente isolato su una copia del repository senza `tests/`, `test-cases.md` ed `eval-results.md`; valutazione a posteriori di un giudice esterno contro la colonna Atteso e SKILL.md. Una sola esecuzione, un solo modello: indicativa. Legenda «come atteso»: SÌ, SÌ\* (il messaggio non conteneva un dato che l'Atteso presuppone), NO† (l'Atteso contraddiceva SKILL.md), NO‡ (il validatore imponeva una forma diversa), NO (scelta dell'agente).

Rivalidazione: le stesse schede, non modificate, passate ai validatori corretti; «dopo normalizzazione» vuol dire su una copia in cui sono stati solo rinominati o aggiunti meccanicamente i campi nuovi dello schema (nessun contenuto cambiato).

| # | validatore 1° | come atteso | temi | commit | rivalidazione con i validatori corretti |
|---|---|---|---|---|---|
| 01 | PASS | SÌ | 9 | adeb953 | FAIL: `maturity.scale` rinominato; PASS dopo normalizzazione |
| 02 | PASS | NO† | 7, 2 | 8081803, 7b555ae | FAIL: campo rinominato; PASS dopo normalizzazione (la maturità MANCANTE resta un difetto non rilevabile) |
| 03 | PASS | SÌ | — | — | PASS |
| 04 | PASS | SÌ | 1 | ab43595 | FAIL: campo rinominato; PASS dopo normalizzazione |
| 05 | PASS | SÌ | 3, 2 | b80136b, 7b555ae | FAIL: campo rinominato; PASS dopo normalizzazione |
| 06 | PASS | SÌ | esiti | c330b02 | FAIL: campo rinominato; PASS dopo normalizzazione |
| 07 | PASS | SÌ\* | 8 | 198af10 | PASS |
| 08 | PASS | SÌ | 8 | 198af10 | PASS |
| 09 | PASS | SÌ | — | — | FAIL: campo rinominato; PASS dopo normalizzazione |
| 10 | PASS | SÌ | 5, 7 | b2824f0, 8081803 | FAIL: maturità VERIFICATO senza scala completa né `readiness_ref`; COMPLETO con prerequisiti DA_CONFERMARE e lacune |

**Temi** (numerazione del giudice): 1 testo incollato `VERIFICATO`, regola unica nel contratto; 2 colonna Atteso allineata a SKILL.md; 3 affermazioni di terzi e quantità a parole; 4 validatori troppo rigidi; 5 validatori troppo permissivi (cifre nei testi, CONFLITTO_FONTI, COMPLETO); 6 schema di technology-readiness; 7 maturità in transfer-strategist; 8 richieste rifiutate, domande, noto, vincoli, discrepanze; 9 origine delle alternative e collegamenti agli esperimenti; 10 convenzione della dichiarazione, soggetti generici, riferimenti; «esiti» precedenza comune degli esiti. Modulo comune dei validatori: 3f75f5e.

**Limiti.** Le regole nuove non sono ancora state riprovate con un agente. Alcuni difetti dell'agente restano non rilevabili dal validatore (per esempio un criterio `IPOTESI` o `DICHIARATO` senza dato dell'utente collegato formalmente a un esperimento che dichiara di provarlo, o una maturità `MANCANTE` quando l'utente ha riferito uno stadio): restano affidati a SKILL.md.
