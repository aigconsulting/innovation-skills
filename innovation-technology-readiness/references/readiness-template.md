# Modello di output: scheda di maturità

JSON validabile, dalla radice del repository, con `python3 scripts/validate_readiness.py <file>` (vedi `example-readiness.json`). Da affiancare in prosa:

1. **Contesto**: tecnologia (o `null`), ambiente d'uso (o `null`), data, scala (nome, versione, fonte, stato).
2. **Esito**: `COMPLETO`, `PARZIALE`, `BLOCCATO_DA_DATI` o `BLOCCATO_DA_FONTI`, con il motivo in una riga.
3. **Valutazioni** per dimensione (`tecnologica`, `produttiva`, `commerciale`, `normativa`): ID `XX-nn`, livello (solo tecnologica) o `null` con motivo, livello dichiarato, descrittori soddisfatti, evidenze (riferimento, tipo, data, esaminata sì/no, descrittore citato, `levels` coperti dalla prova secondo la scala, `claimed_levels` attribuiti dall'utente, campione `sample_size` e `sample_unit`, ambiente della prova `test_environment`), `conflict_note` con `CONFLITTO_FONTI`, stato (sigle del vocabolario comune, elencate nel contratto `references/innovation-contract.md` alla radice del repository).
4. **Gap e prove necessarie**: campione, ambiente, metodo, criteri di accettazione proposti.
5. **Decisioni pendenti** (`pending_decisions`): scala da approvare, prove da commissionare.

Campi comuni (vedi il contratto `references/innovation-contract.md`): richieste rifiutate (`refused_requests`: richiesta, categoria, motivo, rinvio), domande all'utente (`questions`, al massimo 3), ciò che è noto con soggetto o perimetro `null` (`context.known_elements`), vincoli dichiarati (`context.constraints`), affermazioni non riscontrate nei testi (`discrepancies`), decisioni pendenti (`pending_decisions`). Per un rifiuto senza altri dati basta la scheda minima (`context`, `outcome` `BLOCCATO_DA_DATI`, `outcome_reason`, `refused_requests`, `questions`).

Regole di forma: livello solo con prova esaminata per ogni livello da 1 a N e scala dichiarata (`VERIFICATO` solo con scala il cui testo dei descrittori è stato esaminato); tecnologia e ambiente d'uso `null` ammessi solo senza livello assegnato; prova esaminata con livello non assegnabile `DA_CONFERMARE`; `CONFLITTO_FONTI` con almeno due prove esaminate e `conflict_note`; esito secondo la precedenza comune (`BLOCCATO_DA_DATI` se mancano dati dell'utente, `BLOCCATO_DA_FONTI` se l'unico ostacolo sono le fonti, `PARZIALE`, `COMPLETO` senza lacune); un campo non fornito è `null`, mai un segnaposto; nessun campo di prontezza di mercato o conformità.
