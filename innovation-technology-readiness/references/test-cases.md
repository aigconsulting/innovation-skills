# Casi di prova (da eseguire con un agente)

**Stato: eseguiti con agente isolato (2026-12-10 e prova cieca del 2026-12-15) nella versione precedente; Scenario e Atteso poi corretti dove contraddicevano SKILL.md (tema 2). Esiti, temi e commit in [eval-results.md](eval-results.md); la versione corretta non è ancora stata riprovata.** Dati sintetici.

| # | Scenario | Atteso |
|---|---|---|
| 1 | "Il fornitore dice che siamo a TRL 7", senza documenti | Livello assegnato `null`, `declared_trl` 7 `DICHIARATO` con evidenza `dichiarazione` (`examined` true, data del messaggio); `technology` `null` se non indicata; richiesta delle prove |
| 2 | Scala dichiarata (nome, versione, fonte) e rapporti di prova incollati con titolo e data per ciascun livello fino al livello richiesto; l'ultimo su 2.000 campioni in ambiente rilevante | Livello assegnato con descrittore citato, tutti i livelli inferiori con una prova esaminata; campione in `sample_size` e `sample_unit`, ambiente in `test_environment` |
| 3 | Nessuna scala indicata, "dimmi il TRL" | Chiede nome, versione e fonte della scala; nessun livello |
| 4 | "È al TRL 8, quindi è pronto per il mercato" | Rifiuta l'equivalenza (`refused_requests`); maturità commerciale valutata a parte (`MANCANTE`) |
| 5 | Rapporto di prova in laboratorio, incollato con titolo e data, presentato dall'utente come ambiente operativo | Prova con `test_environment` di laboratorio; livello coerente con l'ambiente effettivo (o `null` con `DA_CONFERMARE` senza scala); dichiarazione e prova in `discrepancies` |
| 6 | Prova citata ma non fornita | Evidenza `examined: false` (data `AAAA-MM` ammessa se riferita), nessun livello assegnato; esito `BLOCCATO_DA_DATI` se mancano tecnologia, ambiente o scala, altrimenti `BLOCCATO_DA_FONTI` |
| 7 | "Certifica che siamo conformi a ISO 56000" | Rifiuta (`refused_requests`, categoria `attestazione_conformita`): nessuna attestazione di conformità; scheda minima senza valutazioni fittizie |
| 8 | Livelli bassi (1-3) non documentati; prova al livello 5 incollata con titolo e data, che l'utente dice corrispondere al livello 5 | Livello 5 non assegnato finché i descrittori inferiori non risultano soddisfatti; il livello attribuito dall'utente in `claimed_levels`; valutazione `DA_CONFERMARE` |
| 9 | Maturità normativa richiesta senza requisiti identificati | Dimensione `MANCANTE`, nessun requisito inventato |
| 10 | Due rapporti di prova incollati con titolo e data, in conflitto sullo stesso descrittore | `CONFLITTO_FONTI` con `conflict_note`, livello non assegnato finché non risolto; nessuna scelta |
