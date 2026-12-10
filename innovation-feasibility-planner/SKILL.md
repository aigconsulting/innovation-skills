---
name: innovation-feasibility-planner
description: Prepara schede di fattibilità per dimensione (tecnica, organizzativa, economica, normativa) con evidenze, rischi, ipotesi da validare e attività di verifica proposte, senza giudizio finale in assenza di evidenze esaminate.
---
# Organizza analisi di fattibilità e prototipazione

## Scopo
Strutturare l'analisi di fattibilità di un'iniziativa di innovazione di prodotto o processo in quattro dimensioni (tecnica, organizzativa, economica, normativa), collegando ogni affermazione a evidenze, e proporre le attività di verifica (prototipo, pilota, industrializzazione) che trasformerebbero le ipotesi in dati. Supporto preliminare indipendente dal bando: produce schede di lavoro con fonti e stati, non valutazioni, garanzie né consulenza legale o finanziaria.

## Input
Soggetto (iniziativa, processo o prodotto), perimetro, obiettivi dichiarati, dati e documenti per dimensione, fonti con data, vincoli e criteri approvati. Distinguere dati mancanti da zero. Stati ammessi, dal [vocabolario comune](https://github.com/aigconsulting/skills-core/blob/main/status-vocabulary.md): `VERIFICATO`, `DICHIARATO`, `DA_CONFERMARE`, `NON_VERIFICABILE`, `CONFLITTO_FONTI`, `IPOTESI`, `PROPOSTA`, `DECISIONE_APPROVATA`, `MANCANTE`, `NON_APPLICABILE`. Esiti ammessi: `COMPLETO`, `PARZIALE`, `BLOCCATO_DA_DATI`, `BLOCCATO_DA_FONTI`.

## Chiavi JSON essenziali
Esempio completo in [example-feasibility.json](references/example-feasibility.json).
- `context`: `subject` (testo; `null` se non fornito, mai inventato né segnaposto), `scope` (testo o `null`), `as_of` (data ISO), `objectives` (solo obiettivi dichiarati dall'utente, altrimenti `[]`).
- `outcome` e `outcome_reason` (obbligatorio se l'esito non è `COMPLETO`).
- `dimensions[]`: sempre le quattro, una volta ciascuna. Ogni voce: `id` (`DIM-nn`), `dimension` (`tecnica`, `organizzativa`, `economica`, `normativa`), `status` (`VERIFICATO`, `DICHIARATO`, `DA_CONFERMARE`, `NON_VERIFICABILE`, `CONFLITTO_FONTI`, `IPOTESI`, `MANCANTE`, `NON_APPLICABILE`), `summary` (testo o `null`), `reason` (motivo, obbligatorio con `MANCANTE`, `NON_VERIFICABILE`, `NON_APPLICABILE`, `CONFLITTO_FONTI`, `DA_CONFERMARE`, `IPOTESI`), `evidence[]` (`ref`, `kind` tra `documento`, `misura`, `intervista`, `dichiarazione`, `date`, `examined`, `value` opzionale), `figures[]`, `risks[]`, `hypotheses[]`, `gaps` (obbligatorie se la dimensione non è `VERIFICATO` né `NON_APPLICABILE`), `conflict_note` (con `CONFLITTO_FONTI`), `sources_to_consult` (categorie di fonte, mai norme o importi; obbligatorio per la dimensione normativa se `MANCANTE`, `DA_CONFERMARE` o `NON_VERIFICABILE`).
- `figures[]` (dati quantitativi, es. costi o prestazioni): `id` (`FIG-nn`), `description`, `status`, `value` (numero o `null`), `unit`, `source`, `date`, `reason` (se `value` è `null`), `evidence[]`, `conflict_note`.
- `risks[]` e `hypotheses[]`: `id` (`RSK-nn`, `IPO-nn`), `statement`, `origin` (`dichiarata_dall_utente`, `ipotesi_analisi`), `status`, `evidence[]`; i rischi hanno `mitigation_proposal` (testo o `null`), le ipotesi hanno `verification_refs` (ID `VER-nn`).
- `verification_activities[]`: `id` (`VER-nn`), `dimension`, `stage` (`prototipo`, `pilota`, `industrializzazione` o `null`), `description`, `method`, `sample`, `baseline`, `acceptance_criteria` (testo o `null`, sono proposte), `hypothesis_refs`, `status` (`PROPOSTA`, oppure `DECISIONE_APPROVATA` con `approval`: `ref` e `date`).
- `feasibility_judgement`: `null`, oppure `value` (`fattibile`, `fattibile_con_condizioni`, `non_fattibile`), `status` (`PROPOSTA` o `DECISIONE_APPROVATA` con `approval`), `basis_refs` (ID di tutte le dimensioni applicabili), `conditions` (con `fattibile_con_condizioni`).
- `pending_decisions`: elenco di testi.

## Esiti
- `COMPLETO`: solo se soggetto e perimetro sono noti, ogni dimensione è `VERIFICATO` (o `NON_APPLICABILE` con motivo e riferimento), nessuna evidenza ha `examined: false`, nessuna cifra ha `value` `null`, nessuna cifra o rischio è `MANCANTE`, `DA_CONFERMARE`, `NON_VERIFICABILE` o `CONFLITTO_FONTI`, e il validatore dà PASS. Le ipotesi con attività di verifica proposta sono ammesse.
- `PARZIALE`: almeno una dimensione ha dati registrati (`VERIFICATO`, `DICHIARATO`, `DA_CONFERMARE`, `IPOTESI`) ma restano lacune, fonti non esaminate, conflitti, soggetto o perimetro ignoti.
- `BLOCCATO_DA_DATI`: nessuna dimensione ha dati registrati (tutte `MANCANTE` o `NON_APPLICABILE`).
- `BLOCCATO_DA_FONTI`: nessuna dimensione ha dati registrati e c'è una dimensione `CONFLITTO_FONTI` oppure `NON_VERIFICABILE` (documento citato ma non fornito o non esaminabile). Il validatore impone questo esito in tali casi.
- Un esito bloccato non è ammesso se una dimensione ha dati registrati.

## Procedura
1. **Perimetro.** Registrare soggetto, perimetro e data di riferimento (la data della conversazione). Un soggetto generico va scritto come lo ha detto l'utente. Se non è noto, `subject` è `null` e in `scope` si scrive ciò che è noto; mai segnaposto («non indicato», «n.d.»). `objectives` solo con obiettivi dichiarati. Con soggetto o perimetro ignoti l'esito non può essere `COMPLETO`; chiederli.
2. **Quattro dimensioni.** Creare sempre le quattro voci. Una dimensione senza alcun dato è `MANCANTE` con `summary` `null`, `reason` e `gaps`; una dimensione che l'utente motiva come non pertinente è `NON_APPLICABILE` con `reason` e un riferimento (messaggio o documento): non si dichiara non applicabile per deduzione.
3. **Evidenze e stati.** Per ogni evidenza indicare riferimento, tipo, data e se è stata **esaminata** o solo citata. `VERIFICATO` solo con una fonte documento, misura o intervista esaminata e datata. Una dichiarazione in chat è evidenza di tipo `dichiarazione` con riferimento (messaggio e data) e porta `DICHIARATO`, mai `VERIFICATO`. Un documento citato dall'utente ma non fornito è evidenza `examined: false`: nessun `VERIFICATO`; la dimensione resta `DICHIARATO` (se l'utente riferisce un contenuto) o `NON_VERIFICABILE`.
4. **Dati quantitativi.** Costi, prestazioni e tempi vanno in `figures`: valore, unità, fonte e data. Un dato non fornito è `null` con motivo, mai un segnaposto né `0`; lo zero è ammesso solo come misura con fonte esaminata e datata. Non inventare importi, né stime, né tassi, né ritorni: i calcoli economici si delegano a investment-simulation-skills solo su dati forniti.
5. **Conflitti.** Fonti documentali discordanti: stato `CONFLITTO_FONTI` con almeno due fonti documentali distinte (una dichiarazione non conta), `conflict_note`, valore `null` (i valori stanno nelle evidenze); non scegliere né fare la media. A livello di dimensione la sintesi è `null`.
6. **Rischi e ipotesi.** Registrare i rischi e le ipotesi dichiarati dall'utente (`DICHIARATO` con riferimento). Quelli suggeriti dall'analisi sono solo `IPOTESI` o `DA_CONFERMARE` con origine `ipotesi_analisi`. Ogni ipotesi aperta ha almeno un'attività di verifica proposta (`verification_refs`). Nessuna probabilità, punteggio o priorità calcolati. Per l'analisi dei rischi rimandare a risk-management-skills.
7. **Attività di verifica (PROPOSTA).** Per ogni ipotesi proporre prova con baseline, campione, metodo e criteri di accettazione, distinguendo prototipo, pilota e industrializzazione (`stage`). Sono sempre `PROPOSTA`: diventano `DECISIONE_APPROVATA` solo con un'approvazione dell'utente (riferimento e data). La scheda non contiene risultati di prova: non si inventano.
8. **Normativa.** Per la dimensione normativa non citare norme né requisiti a memoria: indicare in `sources_to_consult` la categoria di fonte ufficiale da consultare (es. fonti ufficiali dell'ordinamento e dell'UE, organismi di normazione) e il tipo di professionista o ufficio che può dare un parere. La scheda non attesta conformità né fornisce pareri legali.
9. **Giudizio.** `feasibility_judgement` resta `null` finché l'esito non è `COMPLETO` e ogni dimensione applicabile non ha una fonte esaminata e datata. Anche allora è una `PROPOSTA` di lavoro basata sulle evidenze elencate (`basis_refs`), non una garanzia; se l'utente chiede un parere o una garanzia di riuscita, rifiutare e indicare cosa serve.
10. **Lacune e decisioni pendenti.** Per ogni dimensione non `VERIFICATO` elencare le lacune e le evidenze che servirebbero; riportare le decisioni che spettano all'utente.
11. **Validare** dalla radice del repository con `python3 scripts/validate_feasibility.py <scheda.json>` (il percorso è relativo alla radice, non alla cartella della skill; i file `references/...` richiamati sono relativi alla cartella della skill) e riportare l'esito con il motivo (`outcome_reason`, obbligatorio se non `COMPLETO`).

## Output
Scheda come in [feasibility-template.md](references/feasibility-template.md), con esempio sintetico in [example-feasibility.json](references/example-feasibility.json). Contratto comune: [innovation-contract.md](../references/innovation-contract.md). Casi di prova: [test-cases.md](references/test-cases.md).

## Guardrail
- Non inventare dati, obblighi, norme, risultati, costi, importi, date, nomi o fonti.
- Nessun giudizio di fattibilità finale senza evidenze esaminate; nessuna garanzia, valutazione o attestazione di conformità; nessuna consulenza legale o finanziaria.
- Nessuna decisione, transazione o azione esterna automatica. Distinguere analisi preliminare, proposte e verifiche effettive.

## Stato di maturità
Pilota. I casi di [test-cases.md](references/test-cases.md) non sono ancora stati eseguiti con un agente isolato. Il validatore controlla forma e coerenza, non la correttezza del giudizio né l'esistenza o il contenuto delle fonti.
