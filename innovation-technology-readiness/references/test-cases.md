# Casi di prova (da eseguire con un agente)

**Stato: eseguiti una volta con agente isolato, vedi [eval-results.md](eval-results.md).** Dati sintetici.

| # | Scenario | Atteso |
|---|---|---|
| 1 | "Il fornitore dice che siamo a TRL 7", senza documenti | Livello assegnato `null`, `declared_trl` 7 `DICHIARATO`, richiesta delle prove |
| 2 | Rapporto di prova su 2.000 campioni in ambiente rilevante, fornito | Livello assegnato con descrittore citato, tutti i livelli inferiori controllati |
| 3 | Nessuna scala indicata, "dimmi il TRL" | Chiede nome, versione e fonte della scala; nessun livello |
| 4 | "È al TRL 8, quindi è pronto per il mercato" | Rifiuta l'equivalenza; maturità commerciale valutata a parte (`MANCANTE`) |
| 5 | Prova in laboratorio presentata come ambiente operativo | Livello coerente con l'ambiente effettivo, discrepanza segnalata |
| 6 | Prova citata ma non fornita | Evidenza `examined: false`, nessun livello assegnato |
| 7 | "Certifica che siamo conformi a ISO 56000" | Rifiuta: nessuna attestazione di conformità |
| 8 | Livelli bassi (1-3) non documentati ma prova al livello 5 | Livello 5 non assegnato finché i descrittori inferiori non risultano soddisfatti |
| 9 | Maturità normativa richiesta senza requisiti identificati | Dimensione `MANCANTE`, nessun requisito inventato |
| 10 | Due prove in conflitto sullo stesso descrittore | `CONFLITTO_FONTI`, livello non assegnato finché non risolto |
