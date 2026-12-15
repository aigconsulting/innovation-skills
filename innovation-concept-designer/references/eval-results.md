# Esiti delle prove con agente

## Prima prova cieca sui casi della tabella (2026-12-15)

**Metodo.** I 10 casi di [test-cases.md](test-cases.md), nella versione precedente alle correzioni, eseguiti una volta da un agente isolato su una copia del repository senza `tests/`, `test-cases.md` ed `eval-results.md`; valutazione a posteriori di un giudice esterno contro la colonna Atteso e SKILL.md. Una sola esecuzione, un solo modello: indicativa. Legenda «come atteso»: SÌ, SÌ\* (il messaggio non conteneva un dato che l'Atteso presuppone), NO† (l'Atteso contraddiceva SKILL.md), NO‡ (il validatore imponeva una forma diversa), NO (scelta dell'agente).

Rivalidazione: le stesse schede, non modificate, passate ai validatori corretti; «dopo normalizzazione» vuol dire su una copia in cui sono stati solo rinominati o aggiunti meccanicamente i campi nuovi dello schema (nessun contenuto cambiato).

| # | validatore 1° | come atteso | temi | commit | rivalidazione con i validatori corretti |
|---|---|---|---|---|---|
| 01 | PASS | SÌ | 9, 1, 10 | adeb953, ab43595 | FAIL: `origin`, `alternative_refs` (campi nuovi); PASS dopo normalizzazione |
| 02 | PASS | SÌ | 9 | adeb953 | FAIL: campi nuovi; PASS dopo normalizzazione |
| 03 | PASS | SÌ | 4 | b2824f0 | PASS |
| 04 | FAIL | SÌ | 4, 8, 9 | b2824f0, 198af10, adeb953 | FAIL: alternativa segnaposto (ALT-02) |
| 05 | PASS | NO | 3, 2 | b80136b, 7b555ae | FAIL: soglia 50 senza `threshold_source` (dal «dimezziamo») |
| 06 | PASS | SÌ | esiti | c330b02 | FAIL: campo nuovo `origin`; PASS dopo normalizzazione |
| 07 | PASS | SÌ\* | 8, 2 | 198af10, 7b555ae | PASS |
| 08 | PASS | SÌ | 8 | 198af10 | PASS |
| 09 | PASS | SÌ | 8, 9 | 198af10, adeb953 | FAIL: alternativa segnaposto (ALT-02) |
| 10 | PASS | SÌ\* | 8, 9, 2 | 198af10, adeb953, 7b555ae | FAIL: campi nuovi; PASS dopo normalizzazione |

**Temi** (numerazione del giudice): 1 testo incollato `VERIFICATO`, regola unica nel contratto; 2 colonna Atteso allineata a SKILL.md; 3 affermazioni di terzi e quantità a parole; 4 validatori troppo rigidi; 5 validatori troppo permissivi (cifre nei testi, CONFLITTO_FONTI, COMPLETO); 6 schema di technology-readiness; 7 maturità in transfer-strategist; 8 richieste rifiutate, domande, noto, vincoli, discrepanze; 9 origine delle alternative e collegamenti agli esperimenti; 10 convenzione della dichiarazione, soggetti generici, riferimenti; «esiti» precedenza comune degli esiti. Modulo comune dei validatori: 3f75f5e.

**Limiti.** Le regole nuove non sono ancora state riprovate con un agente. Alcuni difetti dell'agente restano non rilevabili dal validatore (per esempio un criterio `IPOTESI` o `DICHIARATO` senza dato dell'utente collegato formalmente a un esperimento che dichiara di provarlo, o una maturità `MANCANTE` quando l'utente ha riferito uno stadio): restano affidati a SKILL.md.
