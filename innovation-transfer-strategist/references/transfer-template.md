# Modello di output: scheda di trasferimento tecnologico

JSON validabile, dalla radice del repository, con `python3 scripts/validate_transfer.py <file>` (vedi `example-transfer.json`). Da affiancare in prosa:

1. **Contesto**: soggetto (o `null`), perimetro (o `null`), data, obiettivi dichiarati.
2. **Esito**: `COMPLETO`, `PARZIALE`, `BLOCCATO_DA_DATI` o `BLOCCATO_DA_FONTI`, con il motivo in una riga (`outcome_reason`, obbligatorio se non `COMPLETO`).
3. **Tecnologia e maturità**: descrizione, stato, evidenze (riferimento, tipo, data, esaminata sì/no), maturità: livello con scala (`scale_name`, `scale_version`, `scale_source`) `DICHIARATO` se riportato da un documento o dall'utente, `VERIFICATO` solo con una scheda di innovation-technology-readiness (`readiness_ref`); stadio senza scala in `declared_stage` (`DICHIARATO`); lacune.
4. **Fabbisogni** (`FAB-nn`): enunciato, origine (dichiarata o da documento), stato, evidenze.
5. **Modalità** (sempre cinque: sviluppo interno, acquisto, collaborazione, licenza, non intervenire): per ciascuna `OPT-nn`, stato, sintesi, evidenze, dati quantitativi (`FIG-nn`), rischi (`RSK-nn`), prerequisiti (`PRE-nn`), ipotesi (`IPO-nn`), lacune, categorie di fonte da consultare. Nessuna scelta, punteggio o ranking.
6. **Verifiche proposte** (`VER-nn`, `PROPOSTA`): metodo, campione, baseline, criterio proposto, prerequisiti o ipotesi collegati. Nessun risultato.
7. **Profili di partner** (`PRF-nn`, `PROPOSTA`): tipo di soggetto e competenze cercate, categorie di fonte; mai nomi, contatti o disponibilità.
8. **Questioni di proprietà intellettuale da rinviare** (`ip_referral`): elenco di questioni per intellectual-property-skills e per un professionista abilitato; nessuna valutazione di brevettabilità, titolarità o proprietà.
9. **Lacune e decisioni pendenti**: dati e approvazioni che spettano all'utente.

Campi comuni (vedi il contratto `references/innovation-contract.md`): richieste rifiutate (`refused_requests`: richiesta, categoria, motivo, rinvio), domande all'utente (`questions`, al massimo 3), ciò che è noto con soggetto o perimetro `null` (`context.known_elements`), vincoli dichiarati (`context.constraints`), affermazioni non riscontrate nei testi (`discrepancies`), decisioni pendenti (`pending_decisions`). Per un rifiuto senza altri dati basta la scheda minima (`context`, `outcome` `BLOCCATO_DA_DATI`, `outcome_reason`, `refused_requests`, `questions`).

Regole di forma: `VERIFICATO` solo con evidenza esaminata e datata, mai con la sola dichiarazione in chat; `DICHIARATO` con riferimento; `CONFLITTO_FONTI` con almeno due fonti documentali distinte ed esaminate e valore `null`; date parziali (`AAAA-MM`, `AAAA`) solo per fonti citate non esaminate; segnaposto rifiutato solo se è l'intero valore; campo non fornito `null` con motivo, mai segnaposto né `0` non misurato; cifre solo nei campi numerici; prerequisiti e ipotesi dell'analisi solo `IPOTESI` o `DA_CONFERMARE`, ciascuno con una verifica; esito diverso da `COMPLETO` con motivo; `COMPLETO` mai con soggetto o perimetro ignoti, fonti non esaminate, cifre `null` o dati aperti; nessuna scelta della modalità, garanzia, parere legale o finanziario, ROI, punteggio, valutazione di brevettabilità o proprietà.
