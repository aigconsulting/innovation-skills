---
name: innovation-concept-designer
description: Prepara schede di progettazione di concetto da esigenze documentate o dichiarate, con requisiti proposti, alternative confrontate per criteri (senza scelta né punteggi), ipotesi ed esperimenti minimi proposti.
---
# Progetta concetti di prodotto e processo innovativi

## Scopo
Tradurre esigenze documentate o dichiarate in requisiti proposti e criteri di accettazione, confrontare alternative (compresa quella di non intervenire) su valore, fattibilità, costi, rischi e sostenibilità, separare ipotesi e requisiti verificati e proporre esperimenti minimi con metriche e criteri di successo. Supporto preliminare indipendente dal bando: produce schede di lavoro con fonti e stati; non sceglie l'alternativa, non assegna punteggi, non dà garanzie né consulenza legale o finanziaria. La decisione spetta all'utente.

## Input
Soggetto (prodotto, processo o iniziativa), perimetro, obiettivi dichiarati, esigenze e documenti, fonti con data, vincoli e criteri approvati. Distinguere dati mancanti da zero. Stati ammessi, dal vocabolario comune copiato nel [contratto comune](../references/innovation-contract.md): `VERIFICATO`, `DICHIARATO`, `DA_CONFERMARE`, `NON_VERIFICABILE`, `CONFLITTO_FONTI`, `IPOTESI`, `PROPOSTA`, `DECISIONE_APPROVATA`, `MANCANTE`, `NON_APPLICABILE`. Esiti ammessi: `COMPLETO`, `PARZIALE`, `BLOCCATO_DA_DATI`, `BLOCCATO_DA_FONTI`.

## Chiavi JSON essenziali
Esempio completo in [example-concept.json](references/example-concept.json).
- `context`: `subject` (testo o `null`), `scope` (testo o `null`), `as_of` (data ISO), `objectives` (solo obiettivi dichiarati, altrimenti `[]`).
- `outcome` e `outcome_reason` (obbligatorio se l'esito non è `COMPLETO`).
- `needs[]`: `id` (`NEE-nn`), `statement`, `origin` (`dichiarata_dall_utente` o `da_documento`; mai dedotta dall'analisi), `status` (`VERIFICATO`, `DICHIARATO`, `DA_CONFERMARE`, `NON_VERIFICABILE`, `CONFLITTO_FONTI`, `IPOTESI`), `evidence[]` (`ref`, `kind` tra `documento`, `misura`, `intervista`, `dichiarazione`, `date`, `examined`, `value` opzionale), `conflict_note` (con `CONFLITTO_FONTI`).
- `requirements[]`: `id` (`REQ-nn`), `statement`, `origin` (`dichiarata_dall_utente`, `da_documento`, `derivata_da_esigenza`), `status` (i requisiti derivati sono `PROPOSTA`, oppure `DECISIONE_APPROVATA` con `approval`: `ref` e `date`; anche `IPOTESI` o `DA_CONFERMARE`), `need_refs` (ID `NEE-nn` esistenti), `evidence[]`, `acceptance_criteria` (`null` oppure oggetto: `text`, `metric`, `threshold` numero o `null`, `unit`, `status` `PROPOSTA` o `DECISIONE_APPROVATA` con `approval`).
- `alternatives[]`: `id` (`ALT-nn`), `kind` (`non_intervenire`, `concetto`, `altro`), `description`, `requirement_refs`, `assessments[]`: sempre i cinque criteri `valore`, `fattibilita`, `costi`, `rischi`, `sostenibilita`, ciascuno una volta, con `status` (anche `MANCANTE`, `NON_APPLICABILE`), `note` (testo o `null`; `null` con `MANCANTE` e `CONFLITTO_FONTI`), `reason` (obbligatorio con `MANCANTE`, `NON_VERIFICABILE`, `NON_APPLICABILE`, `CONFLITTO_FONTI`, `DA_CONFERMARE`, `IPOTESI`), `evidence[]`, `figure_refs` (ID `FIG-nn`), `experiment_refs` (obbligatori con `IPOTESI` o `DA_CONFERMARE`). Sempre presente l'alternativa `non_intervenire`.
- `figures[]` (costi, prestazioni): `id` (`FIG-nn`), `description`, `status`, `value` (numero o `null`), `unit`, `source`, `date`, `reason` (se `value` è `null`), `evidence[]`, `conflict_note`.
- `hypotheses[]` e `risks[]`: `id` (`IPO-nn`, `RSK-nn`), `statement`, `origin` (`dichiarata_dall_utente`, `ipotesi_analisi`), `status`, `evidence[]`; le ipotesi hanno `verification_refs` (ID `EXP-nn`), i rischi `mitigation_proposal` (testo o `null`).
- `experiments[]`: `id` (`EXP-nn`), `description`, `metric`, `method`, `sample`, `baseline` (testo o `null`), `acceptance_criteria` (criterio di successo proposto, come sopra), `hypothesis_refs` (ID `IPO-nn`), `status` (`PROPOSTA`, o `DECISIONE_APPROVATA` con `approval`). Nessun campo di risultato.
- `gaps`, `pending_decisions`: elenchi di testi.
- Segnaposto: rifiutato solo se costituisce l'**intero** valore («non indicato», «n.d.», «TBD», «da definire»); frasi descrittive ammesse. Dato assente: `null` con `reason`, mai segnaposto né `0`.
- Date: `AAAA-MM-GG`; `AAAA-MM` o `AAAA` solo per una fonte citata e non esaminata (`examined` false) e per cifre non `VERIFICATO`.
- Cifre e soglie nei campi numerici (`value`, `threshold`, con `unit` e fonte), non nei testi descrittivi (`description`, `statement`, `note`, `text`).

## Esiti
Precedenza comune (vedi [contratto comune](../references/innovation-contract.md)): `BLOCCATO_DA_DATI` quando nessun risultato si può produrre per dati che l'utente può dare; `BLOCCATO_DA_FONTI` quando l'unico ostacolo sono le fonti; `PARZIALE` con almeno un risultato e lacune; `COMPLETO` senza lacune.
- **Risultato** in questa skill: almeno un'esigenza registrata (`VERIFICATO`, `DICHIARATO`, `DA_CONFERMARE`, `IPOTESI`).
- `BLOCCATO_DA_DATI`: nessuna esigenza fornita (per esempio solo una richiesta di scelta o di garanzia, rifiutata).
- `BLOCCATO_DA_FONTI`: nessuna esigenza registrata e le esigenze fornite sono tutte `NON_VERIFICABILE` (documento citato ma non fornito) o `CONFLITTO_FONTI`. Il validatore impone la precedenza.
- `PARZIALE`: almeno un'esigenza registrata, con lacune (fonti non esaminate, conflitti, cifre `null`, valutazioni aperte, soggetto o perimetro ignoti).
- `COMPLETO`: solo se soggetto e perimetro sono noti, tutte le esigenze sono `VERIFICATO` o `DICHIARATO`, c'è almeno un requisito e almeno un concetto oltre a `non_intervenire`, nessuna valutazione è `MANCANTE`, `DA_CONFERMARE`, `NON_VERIFICABILE` o `CONFLITTO_FONTI`, tutte le cifre sono `VERIFICATO` con valore (i fatti richiedono una fonte esaminata), nessuna evidenza ha `examined: false`, `gaps` è vuoto, e il validatore dà PASS. Valutazioni `IPOTESI` con esperimento proposto sono ammesse.
- Senza esigenze registrate non si derivano requisiti, ipotesi né esperimenti.

## Procedura
1. **Perimetro.** Registrare soggetto, perimetro, obiettivi dichiarati e data di riferimento. Se mancano, `null` (mai segnaposto) e chiederli: l'esito non può essere `COMPLETO`.
2. **Esigenze.** Registrare solo esigenze fornite dall'utente o presenti in documenti: nessuna esigenza dedotta. Per ciascuna indicare evidenza, tipo, data e se è stata **esaminata** o solo citata. Evidenze come nel [contratto comune](../references/innovation-contract.md): un testo incollato o allegato, esaminato e datato è `VERIFICATO` per ciò che dice (evidenza `examined` true, `date` del documento, `ref` con titolo e «testo incollato dall'utente»), e i dati che non contiene restano `null` con motivo o `DA_CONFERMARE`; un documento citato ma non fornito, anche se «ricevuto» o «letto» dall'utente, non è esaminato (`examined` false): mai `VERIFICATO`, mai contenuto inventato; una dichiarazione in chat è evidenza `dichiarazione` (`examined` true, data del messaggio) e porta `DICHIARATO`, mai `VERIFICATO`. Un'esigenza sostenuta solo da un documento citato è `NON_VERIFICABILE`. Fonti discordanti: `CONFLITTO_FONTI` solo con due fonti documentali distinte ed esaminate, valore `null`, nessuna scelta né media; se i documenti sono solo citati, `DA_CONFERMARE` con le due cifre in `evidence[].value`.
3. **Requisiti.** Tradurre ogni esigenza registrata in requisiti con `need_refs` e criteri di accettazione proposti. I requisiti dell'analisi sono `PROPOSTA`, non dati; diventano `DECISIONE_APPROVATA` solo con approvazione dell'utente (riferimento e data). Le soglie vanno in `threshold` e `unit`, mai nel testo.
4. **Dati quantitativi.** Costi e prestazioni in `figures`: valore, unità, fonte, data. Dato non fornito: `null` con motivo, mai `0` né stime inventate. Calcoli economici: delegare a investment-simulation-skills solo su dati forniti.
5. **Alternative.** Per ogni alternativa, compresa `non_intervenire`, compilare i cinque criteri; con dati assenti `MANCANTE` con motivo. Nessun punteggio, peso, ranking, scelta o raccomandazione: i criteri si confrontano per righe, con ipotesi e limiti. `NON_APPLICABILE` solo con motivo e riferimento dell'utente (dichiarato, non verificato: richiederne conferma in `pending_decisions`).
6. **Ipotesi e rischi.** Quelli dell'utente sono `DICHIARATO` con riferimento; quelli dell'analisi solo `IPOTESI` o `DA_CONFERMARE` con origine `ipotesi_analisi`. Ogni ipotesi aperta e ogni valutazione `IPOTESI` o `DA_CONFERMARE` rimanda ad almeno un esperimento. Per i rischi rimandare a risk-management-skills.
7. **Esperimenti minimi.** Proporre per ciascuna ipotesi un esperimento con metrica, baseline, campione, metodo e criterio di successo `PROPOSTA`. Mai risultati, mai esiti presunti.
8. **Richieste di scelta o garanzia.** Se l'utente chiede quale alternativa scegliere o la garanzia di riuscita, rifiutare, spiegare che la scheda offre opzioni, ipotesi e limiti e indicare cosa servirebbe (dati, esperimento); la decisione resta dell'utente. Il validatore rifiuta chiavi e frasi di scelta, raccomandazione o garanzia nei campi di output.
9. **Lacune e decisioni pendenti.** Elencare `gaps` e le decisioni dell'utente (approvazioni, conferme).
10. **Validare** dalla radice del repository con `python3 scripts/validate_concept.py <scheda.json>` (il percorso è relativo alla radice; i file `references/...` richiamati sono relativi alla cartella della skill) e riportare l'esito con il motivo (`outcome_reason`).

## Output
Scheda come in [concept-template.md](references/concept-template.md), con esempio in [example-concept.json](references/example-concept.json). Contratto comune: [innovation-contract.md](../references/innovation-contract.md). Casi di prova: [test-cases.md](references/test-cases.md).

## Guardrail
- Non inventare dati, obblighi, norme, risultati, costi, importi, date, nomi o fonti; per i riferimenti normativi indicare la categoria di fonte ufficiale da consultare, mai numeri o articoli.
- Nessuna scelta dell'alternativa, nessun punteggio, nessuna garanzia, valutazione o parere legale o finanziario. Nessuna decisione, transazione o azione esterna automatica. Distinguere analisi preliminare, proposte e verifiche effettive.
- Per criteri di un bando usare i cataloghi funding.

## Stato di maturità
Pilota. I 10 casi di [test-cases.md](references/test-cases.md) non sono ancora stati eseguiti con un agente isolato. Il validatore controlla forma e coerenza, non la correttezza del giudizio né l'esistenza o il contenuto delle fonti.
