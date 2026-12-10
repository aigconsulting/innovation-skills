# Modello di output: scheda delle esigenze

JSON validabile, dalla radice del repository, con `python3 scripts/validate_needs.py <file>` (vedi `example-needs.json`). Da affiancare in prosa:

1. **Contesto**: soggetto, perimetro (o `null`), data, obiettivi, criteri approvati dall'utente (ID, testo, fonte).
2. **Esito**: `COMPLETO`, `PARZIALE`, `BLOCCATO_DA_DATI` o `BLOCCATO_DA_FONTI`, con il motivo in una riga (`outcome_reason`, obbligatorio se non `COMPLETO`).
3. **Esigenze**: ID `ESI-nn`, tipo (`esigenza`, `opportunita`), formulazione, origine (`dichiarata_dall_utente` oppure `ipotesi_analisi`), baseline (descrizione, valore, unità, fonte, data; `null` con motivo se non fornita), evidenze (riferimento, tipo, data, esaminata sì/no), stato (sigle del [vocabolario comune](https://github.com/aigconsulting/skills-core/blob/main/status-vocabulary.md)), lacune.
4. **Alternative**: sempre inclusa `non intervenire`; soluzioni presunte dall'utente registrate qui.
5. **Decisioni pendenti**: conferme richieste all'utente, criteri da approvare.

Regole di forma: un'esigenza di origine analisi è solo `IPOTESI` o `DA_CONFERMARE`; `DICHIARATO` richiede il riferimento alla fonte; `VERIFICATO` solo con evidenza esaminata e datata; `CONFLITTO_FONTI` con almeno due evidenze; un campo non fornito è `null`, mai un segnaposto né `0`; priorità e punteggi solo con `criteria_refs` verso criteri approvati; `COMPLETO` non con perimetro ignoto.
