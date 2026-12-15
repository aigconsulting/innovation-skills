# Modello di output: scheda delle esigenze

JSON validabile, dalla radice del repository, con `python3 scripts/validate_needs.py <file>` (vedi `example-needs.json`). Da affiancare in prosa:

1. **Contesto**: soggetto, perimetro (o `null`), data, obiettivi, criteri approvati dall'utente (ID, testo, fonte).
2. **Esito**: `COMPLETO`, `PARZIALE`, `BLOCCATO_DA_DATI` o `BLOCCATO_DA_FONTI`, con il motivo in una riga (`outcome_reason`, obbligatorio se non `COMPLETO`).
3. **Esigenze**: ID `ESI-nn`, tipo (`esigenza`, `opportunita`), formulazione, origine (`dichiarata_dall_utente` oppure `ipotesi_analisi`), baseline (descrizione, valore, unità, fonte, data; `null` con motivo se non fornita), evidenze (riferimento, tipo, data, esaminata sì/no), stato (sigle del vocabolario comune, elencate nel contratto `references/innovation-contract.md` alla radice del repository), lacune.
3 bis. **Osservazioni** (`observations`, opzionale): dati dichiarati senza esigenza (ID `OSS-nn`, stato, valore, unità, fonte, data) e conflitti di fonti senza esigenza (`CONFLITTO_FONTI`, valore `null`, due evidenze con il proprio valore, `conflict_note`).
4. **Alternative**: sempre inclusa `non intervenire`; soluzioni presunte dall'utente registrate qui.
5. **Decisioni pendenti**: conferme richieste all'utente, criteri da approvare.

Campi comuni (vedi il contratto `references/innovation-contract.md`): richieste rifiutate (`refused_requests`: richiesta, categoria, motivo, rinvio), domande all'utente (`questions`, al massimo 3), ciò che è noto con soggetto o perimetro `null` (`context.known_elements`), vincoli dichiarati (`context.constraints`), affermazioni non riscontrate nei testi (`discrepancies`), decisioni pendenti (`pending_decisions`). Per un rifiuto senza altri dati basta la scheda minima (`context`, `outcome` `BLOCCATO_DA_DATI`, `outcome_reason`, `refused_requests`, `questions`).

Regole di forma: un'esigenza di origine analisi è solo `IPOTESI` o `DA_CONFERMARE`; `DICHIARATO` richiede il riferimento alla fonte; `VERIFICATO` solo con evidenza esaminata e datata; `CONFLITTO_FONTI` con almeno due evidenze; un campo non fornito è `null`, mai un segnaposto né `0`; priorità e punteggi solo con `criteria_refs` verso criteri approvati; `COMPLETO` non con perimetro o soggetto ignoto; nessun segnaposto testuale in soggetto e perimetro (`null` e ciò che è noto in `scope`); senza esigenze, un dato dichiarato dà `BLOCCATO_DA_DATI` e un conflitto di fonti `BLOCCATO_DA_FONTI`.
