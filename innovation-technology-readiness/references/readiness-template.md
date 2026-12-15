# Modello di output: scheda di maturità

JSON validabile con `python3 scripts/validate_readiness.py <file>` (vedi `example-readiness.json`). Da affiancare in prosa:

1. **Contesto**: tecnologia, ambiente d'uso, data, scala (nome, versione, fonte, stato).
2. **Esito**: `COMPLETO`, `PARZIALE`, `BLOCCATO_DA_DATI` o `BLOCCATO_DA_FONTI`, con il motivo in una riga.
3. **Valutazioni** per dimensione (`tecnologica`, `produttiva`, `commerciale`, `normativa`): ID `XX-nn`, livello (solo tecnologica) o `null` con motivo, livello dichiarato, descrittori soddisfatti, evidenze (riferimento, tipo, data, esaminata sì/no, descrittore citato, `levels` coperti dalla prova), stato (sigle del vocabolario comune, elencate nel contratto `references/innovation-contract.md` alla radice del repository).
4. **Gap e prove necessarie**: campione, ambiente, metodo, criteri di accettazione proposti.
5. **Decisioni pendenti**: scala da approvare, prove da commissionare.

Regole di forma: livello solo con prova esaminata per ogni livello da 1 a N e scala dichiarata (`VERIFICATO` solo con scala il cui testo dei descrittori è stato esaminato); ambiente d'uso `null` ammesso solo senza livello assegnato; un campo non fornito è `null`, mai un segnaposto; nessun campo di prontezza di mercato o conformità.
