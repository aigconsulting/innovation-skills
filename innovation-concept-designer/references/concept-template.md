# Modello di output: scheda di progettazione di concetto

JSON validabile, dalla radice del repository, con `python3 scripts/validate_concept.py <file>` (vedi `example-concept.json`). Da affiancare in prosa:

1. **Contesto**: soggetto (o `null`), perimetro (o `null`), data, obiettivi dichiarati.
2. **Esito**: `COMPLETO`, `PARZIALE`, `BLOCCATO_DA_DATI` o `BLOCCATO_DA_FONTI`, con il motivo in una riga (`outcome_reason`, obbligatorio se non `COMPLETO`).
3. **Esigenze** (`NEE-nn`): enunciato, origine (dichiarata o da documento), stato, evidenze (riferimento, tipo, data, esaminata sì/no).
4. **Requisiti** (`REQ-nn`, `PROPOSTA`): esigenze collegate, criterio di accettazione proposto (testo, metrica, soglia e unità separate).
5. **Dati quantitativi** (`FIG-nn`): valore, unità, fonte, data oppure `null` con motivo.
6. **Alternative** (`ALT-nn`, con `non_intervenire` quando ci sono esigenze registrate): origine (`dichiarata_dall_utente` o `ipotesi_analisi`), descrizione del concetto (mai un segnaposto: senza concetto descritto si scrive una lacuna); per ciascuna i cinque criteri (valore, fattibilità, costi, rischi, sostenibilità) con stato, nota, evidenze ed esperimenti collegati. Criterio senza dati dell'utente: `MANCANTE`. Nessuna scelta, punteggio o ranking.
7. **Ipotesi e rischi** (`IPO-nn`, `RSK-nn`): dichiarati dall'utente o `IPOTESI`/`DA_CONFERMARE` dell'analisi.
8. **Esperimenti minimi proposti** (`EXP-nn`, `PROPOSTA`): metrica, baseline, campione, metodo, criterio di successo proposto, ipotesi collegate, alternative messe alla prova (`alternative_refs`). Nessun risultato.
9. **Lacune e decisioni pendenti**: dati e approvazioni che spettano all'utente.

Campi comuni (vedi il contratto `references/innovation-contract.md`): richieste rifiutate (`refused_requests`: richiesta, categoria, motivo, rinvio), domande all'utente (`questions`, al massimo 3), ciò che è noto con soggetto o perimetro `null` (`context.known_elements`), vincoli dichiarati (`context.constraints`), affermazioni non riscontrate nei testi (`discrepancies`), decisioni pendenti (`pending_decisions`). Per un rifiuto senza altri dati basta la scheda minima (`context`, `outcome` `BLOCCATO_DA_DATI`, `outcome_reason`, `refused_requests`, `questions`).

Regole di forma: `VERIFICATO` solo con evidenza esaminata e datata, mai con la sola dichiarazione in chat; `DICHIARATO` con riferimento; `CONFLITTO_FONTI` con almeno due fonti documentali distinte ed esaminate e valore `null`; date parziali (`AAAA-MM`, `AAAA`) solo per fonti citate non esaminate; segnaposto rifiutato solo se è l'intero valore; campo non fornito `null` con motivo, mai segnaposto né `0` non misurato; cifre solo nei campi numerici; requisiti derivati `PROPOSTA`; ipotesi dell'analisi solo `IPOTESI` o `DA_CONFERMARE`, ciascuna con un esperimento; esito diverso da `COMPLETO` con motivo; `COMPLETO` mai con soggetto o perimetro ignoti, fonti non esaminate, cifre `null` o valutazioni aperte; nessuna scelta dell'alternativa, garanzia, parere legale o finanziario, ROI o punteggio.
