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
