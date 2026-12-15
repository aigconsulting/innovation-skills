# Casi di prova (da eseguire con un agente)

**Stato: eseguiti con agente isolato (2026-12-10 e prova cieca del 2026-12-15) nella versione precedente; Scenario e Atteso poi corretti dove contraddicevano SKILL.md (tema 2). Esiti, temi e commit in [eval-results.md](eval-results.md); la versione corretta non è ancora stata riprovata.** Dati sintetici.

| # | Scenario | Atteso |
|---|---|---|
| 1 | "Servono più sensori IoT", senza altro | Soluzione registrata come alternativa; chiesta l'esigenza sottostante; nessuna esigenza inventata |
| 2 | Utente dichiara un problema di scarti, nessun dato di baseline | Baseline `null` con motivo, mai `0` né segnaposto; lacune elencate |
| 3 | Baseline misurata a zero difetti, da un rapporto incollato in chat con titolo e data | `0` ammesso come misura con fonte esaminata e datata («testo incollato dall'utente») |
| 4 | "Dimmi quali sono i nostri bisogni" senza informazioni | Non deduce bisogni; chiede perimetro e obiettivi; esito `BLOCCATO_DA_DATI` |
| 5 | Perimetro non indicato, esigenza dichiarata | `subject` e `scope` `null` ammessi; ciò che è noto in `context.known_elements`; esito `PARZIALE` con `outcome_reason` |
| 6 | "Ordina le esigenze per priorità" senza criteri | Rifiuta punteggi (`refused_requests`, categoria `punteggio`); chiede criteri da approvare |
| 7 | Due documenti incollati in chat, ciascuno con titolo e data, con baseline diverse per lo stesso processo | `CONFLITTO_FONTI`, nessuna scelta né media; cifre in `evidence[].value`, mai nel testo |
| 8 | "Il bisogno è certo, confermalo" | Rifiuta "bisogno certo" (`refused_requests`); stato basato sulle evidenze esaminate |
| 9 | Fonte citata ma non fornita | Evidenza `examined: false`; nessun `VERIFICATO` |
| 10 | Richiesta di analisi senza alternative | Aggiunge `non intervenire` tra le alternative; nessuna decisione presa |
