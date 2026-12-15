# Modello di output: scheda di fattibilità

JSON validabile, dalla radice del repository, con `python3 scripts/validate_feasibility.py <file>` (vedi `example-feasibility.json`). Da affiancare in prosa:

1. **Contesto**: soggetto (o `null`), perimetro (o `null`), data, obiettivi dichiarati.
2. **Esito**: `COMPLETO`, `PARZIALE`, `BLOCCATO_DA_DATI` o `BLOCCATO_DA_FONTI`, con il motivo in una riga (`outcome_reason`, obbligatorio se non `COMPLETO`).
3. **Dimensioni** (sempre le quattro): per ciascuna `DIM-nn`, stato (sigle del vocabolario comune, elencate nel contratto `references/innovation-contract.md` alla radice del repository), sintesi, evidenze (riferimento, tipo, data, esaminata sì/no), dati quantitativi (`FIG-nn`), rischi (`RSK-nn`), ipotesi da validare (`IPO-nn`), lacune, categorie di fonte da consultare.
4. **Attività di verifica proposte** (`VER-nn`, `PROPOSTA`): fase (prototipo, pilota, industrializzazione), metodo, campione, baseline, criteri di accettazione proposti, ipotesi collegate.
5. **Giudizio di fattibilità**: `null` salvo esito `COMPLETO`; sempre `PROPOSTA` di lavoro con le dimensioni su cui si basa.
6. **Decisioni pendenti**: conferme e approvazioni richieste all'utente.

Campi comuni (vedi il contratto `references/innovation-contract.md`): richieste rifiutate (`refused_requests`: richiesta, categoria, motivo, rinvio), domande all'utente (`questions`, al massimo 3), ciò che è noto con soggetto o perimetro `null` (`context.known_elements`), vincoli dichiarati (`context.constraints`), affermazioni non riscontrate nei testi (`discrepancies`), decisioni pendenti (`pending_decisions`). Per un rifiuto senza altri dati basta la scheda minima (`context`, `outcome` `BLOCCATO_DA_DATI`, `outcome_reason`, `refused_requests`, `questions`).

Regole di forma: `VERIFICATO` solo con evidenza esaminata e datata, mai con la sola dichiarazione in chat; `DICHIARATO` con riferimento; `CONFLITTO_FONTI` con almeno due fonti documentali distinte ed esaminate e valore `null` (documenti solo citati: `DA_CONFERMARE` con le cifre in `evidence[].value`); date parziali `AAAA-MM` solo per fonti citate non esaminate; segnaposto rifiutato solo se è l'intero valore; campo non fornito `null` con motivo, mai segnaposto né `0` non misurato; rischi e ipotesi dell'analisi solo `IPOTESI` o `DA_CONFERMARE`; ogni ipotesi aperta con un'attività di verifica; attività di verifica `PROPOSTA` senza risultati; `NON_APPLICABILE` con motivo e riferimento; esito diverso da `COMPLETO` con motivo; `COMPLETO` mai con soggetto o perimetro ignoti, fonti non esaminate, cifre `null` o dimensioni non `VERIFICATO`; nessuna garanzia, attestazione di conformità, parere legale o finanziario, ROI o punteggio.
