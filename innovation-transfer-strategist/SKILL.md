---
name: innovation-transfer-strategist
description: Prepara schede di trasferimento tecnologico con tecnologia, maturità, fabbisogni, quattro modalità di acquisizione a confronto (più non intervenire), prerequisiti, verifiche proposte e profili di partner senza nomi né contatti; non valuta brevettabilità né proprietà dei risultati.
---
# Supporta trasferimento tecnologico e valorizzazione

## Scopo
Mappare tecnologia, maturità e fabbisogni e confrontare, come opzioni con prerequisiti e verifiche, sviluppo interno, acquisto, collaborazione e licenza (più la scelta di non intervenire). Supporto preliminare indipendente dal bando: produce schede di lavoro con fonti e stati; non sceglie la modalità, non dà garanzie, pareri legali o finanziari. **Non valuta la brevettabilità né la titolarità o la proprietà dei risultati e non verifica la libertà di operare**: le questioni di proprietà intellettuale sono solo elencate in `ip_referral` e rinviate a intellectual-property-skills e a un professionista abilitato. La decisione spetta all'utente.

## Input
Soggetto (tecnologia, iniziativa o prodotto), perimetro, obiettivi dichiarati, descrizione della tecnologia, fabbisogni, documenti e fonti con data, vincoli e criteri approvati. Distinguere dati mancanti da zero. Stati ammessi, dal vocabolario comune copiato nel [contratto comune](../references/innovation-contract.md): `VERIFICATO`, `DICHIARATO`, `DA_CONFERMARE`, `NON_VERIFICABILE`, `CONFLITTO_FONTI`, `IPOTESI`, `PROPOSTA`, `DECISIONE_APPROVATA`, `MANCANTE`, `NON_APPLICABILE`. Esiti ammessi: `COMPLETO`, `PARZIALE`, `BLOCCATO_DA_DATI`, `BLOCCATO_DA_FONTI`.

## Chiavi JSON essenziali
Esempio completo in [example-transfer.json](references/example-transfer.json).
- `context`: `subject` (testo o `null`), `scope` (testo o `null`), `as_of` (data ISO), `objectives` (solo dichiarati, altrimenti `[]`).
- `outcome` e `outcome_reason` (obbligatorio se l'esito non è `COMPLETO`).
- `technology`: `description` (testo o `null`), `status` (`VERIFICATO`, `DICHIARATO`, `DA_CONFERMARE`, `NON_VERIFICABILE`, `CONFLITTO_FONTI`, `IPOTESI`, `MANCANTE`), `reason`, `evidence[]` (`ref`, `kind` tra `documento`, `misura`, `intervista`, `dichiarazione`, `date`, `examined`, `value` opzionale), `gaps`, `maturity` (`null` oppure `status`, `level_label` testo o `null`, `scale` testo o `null`, `evidence[]`, `reason`). Un livello di maturità richiede la scala e lo stato `VERIFICATO` (prova esaminata e datata) o `DICHIARATO` (riferimento); l'attribuzione del livello si fa con innovation-technology-readiness; la maturità tecnologica non equivale alla prontezza commerciale.
- `needs[]` (fabbisogni): `id` (`FAB-nn`), `statement`, `origin` (`dichiarata_dall_utente` o `da_documento`; mai dedotto), `status`, `evidence[]`.
- `options[]`: sempre le cinque voci `sviluppo_interno`, `acquisto`, `collaborazione`, `licenza`, `non_intervenire`, ciascuna una volta (`mode`). Ogni voce: `id` (`OPT-nn`), `status` (come per la tecnologia, più `NON_APPLICABILE` con motivo e riferimento; mai per `non_intervenire`), `summary` (testo o `null`; `null` con `MANCANTE` e `CONFLITTO_FONTI`), `reason` (obbligatorio con `MANCANTE`, `NON_VERIFICABILE`, `NON_APPLICABILE`, `CONFLITTO_FONTI`, `DA_CONFERMARE`, `IPOTESI`), `evidence[]`, `figures[]`, `risks[]`, `prerequisites[]`, `hypotheses[]`, `gaps` (obbligatorie se non `VERIFICATO` né `NON_APPLICABILE`), `sources_to_consult` (categorie di fonte, mai nomi, norme o importi).
- `figures[]` (nell'opzione): `id` (`FIG-nn`), `description`, `status`, `value` (numero o `null`), `unit`, `source`, `date`, `reason` (se `value` è `null`), `evidence[]`, `conflict_note`.
- `prerequisites[]`, `hypotheses[]`, `risks[]`: `id` (`PRE-nn`, `IPO-nn`, `RSK-nn`), `statement`, `origin` (`dichiarata_dall_utente`, `ipotesi_analisi`), `status`, `evidence[]`; prerequisiti e ipotesi hanno `verification_refs` (ID `VER-nn`, obbligatori se `IPOTESI` o `DA_CONFERMARE`), i rischi `mitigation_proposal` (testo o `null`).
- `verification_activities[]`: `id` (`VER-nn`), `description`, `method`, `sample`, `baseline`, `acceptance_criteria` (`null` oppure `text`, `metric`, `threshold` numero o `null`, `unit`, `status` `PROPOSTA`), `target_refs` (ID `PRE-nn` o `IPO-nn`), `option_ref` (ID `OPT-nn` o `null`), `status` (`PROPOSTA`, oppure `DECISIONE_APPROVATA` con `approval`: `ref` e `date`). Nessun campo di risultato.
- `partner_profiles[]`: `id` (`PRF-nn`), `profile_type` (categoria, non un nome), `capabilities_sought` (competenze o risorse cercate), `option_refs`, `sources_to_consult` (categorie di fonte), `status` (`PROPOSTA` o `DECISIONE_APPROVATA` con `approval`). Mai nomi, contatti, indirizzi o disponibilità.
- `ip_referral`: elenco di questioni di proprietà intellettuale da rinviare (senza valutarle); non vuoto se licenza o collaborazione sono applicabili.
- `gaps`, `pending_decisions`: elenchi di testi.
- Segnaposto: rifiutato solo se costituisce l'**intero** valore («non indicato», «n.d.», «TBD», «da definire»); frasi descrittive ammesse. Dato assente: `null` con `reason`, mai segnaposto né `0`.
- Date: `AAAA-MM-GG`; `AAAA-MM` o `AAAA` solo per una fonte citata e non esaminata (`examined` false) e per cifre non `VERIFICATO`.
- Cifre e soglie nei campi numerici (`value`, `threshold`, con `unit` e fonte), non nei testi descrittivi.

## Esiti
Precedenza comune (vedi [contratto comune](../references/innovation-contract.md)): `BLOCCATO_DA_DATI` quando nessun risultato si può produrre per dati che l'utente può dare; `BLOCCATO_DA_FONTI` quando l'unico ostacolo sono le fonti; `PARZIALE` con almeno un risultato e lacune; `COMPLETO` senza lacune.
- **Risultato** in questa skill: un dato registrato (`VERIFICATO`, `DICHIARATO`, `DA_CONFERMARE`, `IPOTESI`) su tecnologia, maturità, fabbisogni o modalità.
- `BLOCCATO_DA_DATI`: nessun risultato e manca la tecnologia o mancano i fabbisogni (dati che l'utente può dare), per esempio una richiesta generica o una richiesta rifiutata senza altri dati.
- `BLOCCATO_DA_FONTI`: nessun risultato, tecnologia e fabbisogni indicati ma tutti `NON_VERIFICABILE` (documenti citati e non forniti) o `CONFLITTO_FONTI`. Il validatore impone la precedenza.
- `PARZIALE`: almeno un risultato, con lacune (fonti non esaminate, conflitti, cifre `null`, soggetto o perimetro ignoti).
- `COMPLETO`: solo se soggetto e perimetro sono noti, la tecnologia è `VERIFICATO` (i fatti richiedono una fonte esaminata), i fabbisogni sono `VERIFICATO` o `DICHIARATO`, la maturità ha livello e scala `VERIFICATO` o `DICHIARATO`, ogni modalità è `VERIFICATO`, `DICHIARATO`, `IPOTESI` con verifica proposta o `NON_APPLICABILE` con riferimento, tutte le cifre sono `VERIFICATO` con valore, nessun prerequisito è `MANCANTE`, `DA_CONFERMARE`, `NON_VERIFICABILE` o `CONFLITTO_FONTI` (ammessi `IPOTESI` con verifica proposta), `gaps` è vuoto, nessuna evidenza ha `examined: false`, e il validatore dà PASS.
- Un esito bloccato non è ammesso con dati registrati; senza dati registrati non si propongono profili di partner, ipotesi, prerequisiti o verifiche.

## Procedura
1. **Perimetro.** Registrare soggetto, perimetro, obiettivi dichiarati e data. Se mancano, `null` (mai segnaposto) e chiederli: l'esito non può essere `COMPLETO`.
2. **Tecnologia e maturità.** Descrivere la tecnologia solo con quanto fornito. Evidenze come nel [contratto comune](../references/innovation-contract.md): un testo incollato o allegato, esaminato e datato è `VERIFICATO` per ciò che dice (evidenza `examined` true, `date` del documento, `ref` con titolo e «testo incollato dall'utente»), e i dati che non contiene restano `null` con motivo o `DA_CONFERMARE`; un documento citato ma non fornito, anche se «ricevuto» o «letto» dall'utente, non è esaminato (`examined` false): mai `VERIFICATO`, mai contenuto inventato; una dichiarazione in chat è evidenza `dichiarazione` (`examined` true, data del messaggio) e porta `DICHIARATO`, mai `VERIFICATO`. Una voce sostenuta solo da un documento citato è `NON_VERIFICABILE`. Il livello di maturità si registra solo con scala dichiarata e stato `VERIFICATO` o `DICHIARATO`; altrimenti `maturity` è `null` o `MANCANTE`: non assegnare livelli.
3. **Fabbisogni.** Solo quelli forniti dall'utente o presenti in documenti: nessuno dedotto.
4. **Fonti discordanti.** `CONFLITTO_FONTI` solo con almeno due fonti documentali distinte ed esaminate, valore `null`, `conflict_note`; nessuna scelta né media. Se i documenti sono solo citati: `DA_CONFERMARE` con le due cifre in `evidence[].value` (`examined` false).
5. **Dati quantitativi.** Costi, canoni e tempi nelle `figures` dell'opzione: valore, unità, fonte, data; dato non fornito `null` con motivo, mai `0` né stime inventate. Calcoli economici: investment-simulation-skills solo su dati forniti.
6. **Le cinque modalità.** Compilare sempre `sviluppo_interno`, `acquisto`, `collaborazione`, `licenza`, `non_intervenire`; senza dati `MANCANTE` con motivo, lacune e categorie di fonte. `NON_APPLICABILE` solo con motivo e riferimento dell'utente (dichiarato, non verificato: chiedere conferma in `pending_decisions`). Per ciascuna elencare prerequisiti e rischi: quelli dell'utente `DICHIARATO`; quelli dell'analisi solo `IPOTESI` o `DA_CONFERMARE`, ciascuno con una verifica proposta. Nessun punteggio, ranking, scelta o raccomandazione: le modalità si presentano come opzioni con prerequisiti, ipotesi e limiti.
7. **Proprietà intellettuale.** Non valutare brevettabilità, titolarità, proprietà dei risultati, diritti di terzi o libertà di operare; non stimare condizioni di licenza. Elencare in `ip_referral` le questioni da sottoporre a intellectual-property-skills e a un professionista abilitato. Se l'utente chiede una valutazione, rifiutare e indicare questo rinvio.
8. **Partner.** Proporre solo profili (tipo di soggetto, competenze cercate) con le categorie di fonte dove cercarli (uffici di trasferimento tecnologico, reti e cluster dell'innovazione); mai nomi, contatti, disponibilità o interesse presunti. Sono `PROPOSTA`.
9. **Verifiche.** Per ogni prerequisito o ipotesi aperti proporre una verifica (metodo, campione, baseline, criterio proposto); sempre `PROPOSTA`, `DECISIONE_APPROVATA` solo con approvazione dell'utente; nessun risultato inventato. Contatti con terzi o impegni restano azioni dell'utente.
10. **Richieste di scelta o garanzia.** Se l'utente chiede quale modalità scegliere, un parere sulla proprietà o la garanzia di esito, rifiutare, spiegare che la scheda offre opzioni, ipotesi e limiti, indicare i dati o le verifiche che servirebbero. Il validatore rifiuta chiavi e frasi di scelta, raccomandazione, garanzia o conclusione su brevettabilità e proprietà.
11. **Lacune e decisioni pendenti.** Elencare `gaps` e le decisioni dell'utente.
12. **Validare** dalla radice del repository con `python3 scripts/validate_transfer.py <scheda.json>` (il percorso è relativo alla radice; i file `references/...` richiamati sono relativi alla cartella della skill) e riportare l'esito con il motivo (`outcome_reason`).

## Output
Scheda come in [transfer-template.md](references/transfer-template.md), con esempio in [example-transfer.json](references/example-transfer.json). Contratto comune: [innovation-contract.md](../references/innovation-contract.md). Casi di prova: [test-cases.md](references/test-cases.md).

## Guardrail
- Non inventare dati, obblighi, norme, risultati, costi, importi, date, nomi, contatti o fonti; non inventare disponibilità o interesse di partner. Per norme e fonti ufficiali indicare la categoria di fonte, mai numeri o articoli.
- Nessuna valutazione di brevettabilità, titolarità o proprietà dei risultati: rinvio a intellectual-property-skills. Nessuna scelta, punteggio, garanzia o parere legale o finanziario.
- Nessuna decisione, transazione o azione esterna automatica. Distinguere analisi preliminare, proposte e verifiche effettive.
- Per criteri di un bando usare i cataloghi funding.

## Stato di maturità
Pilota. I 10 casi di [test-cases.md](references/test-cases.md) non sono ancora stati eseguiti con un agente isolato. Il validatore controlla forma e coerenza, non la correttezza del giudizio né l'esistenza o il contenuto delle fonti.
