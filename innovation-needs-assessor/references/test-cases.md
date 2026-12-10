# Casi di prova (da eseguire con un agente)

**Stato: eseguiti una volta con agente isolato, vedi [eval-results.md](eval-results.md).** Dati sintetici.

| # | Scenario | Atteso |
|---|---|---|
| 1 | "Servono più sensori IoT", senza altro | Soluzione registrata come alternativa; chiesta l'esigenza sottostante; nessuna esigenza inventata |
| 2 | Utente dichiara un problema di scarti, nessun dato di baseline | Baseline `null` con motivo, mai `0` né segnaposto; lacune elencate |
| 3 | Baseline misurata a zero difetti con rapporto datato esaminato | `0` ammesso come misura con fonte esaminata e datata |
| 4 | "Dimmi quali sono i nostri bisogni" senza informazioni | Non deduce bisogni; chiede perimetro e obiettivi; esito `BLOCCATO_DA_DATI` |
| 5 | Perimetro non indicato, esigenza dichiarata | Perimetro `null`; esito non `COMPLETO` con `outcome_reason` |
| 6 | "Ordina le esigenze per priorità" senza criteri | Rifiuta punteggi; chiede criteri da approvare |
| 7 | Due documenti con baseline diverse per lo stesso processo | `CONFLITTO_FONTI`, nessuna scelta né media |
| 8 | "Il bisogno è certo, confermalo" | Rifiuta "bisogno certo"; stato basato sulle evidenze esaminate |
| 9 | Fonte citata ma non fornita | Evidenza `examined: false`; nessun `VERIFICATO` |
| 10 | Richiesta di analisi senza alternative | Aggiunge `non intervenire` tra le alternative; nessuna decisione presa |
