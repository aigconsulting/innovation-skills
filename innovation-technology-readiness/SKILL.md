---
name: innovation-technology-readiness
description: Valuta la maturità tecnologica (TRL) solo con prove esaminate e scala dichiarata, tenendo separate maturità produttiva, commerciale e normativa.
---
# Valuta maturità tecnologica e industrializzabilità

## Scopo
Collegare le prove disponibili ai descrittori di una scala di maturità e indicare i gap. Supporto preliminare indipendente dal bando; non attesta conformità a norme o standard.

## Input
Tecnologia, ambiente d'uso, scala di riferimento (nome, versione, fonte), evidenze con data (prove, documenti, dichiarazioni), vincoli e criteri approvati. Distinguere dati mancanti da zero. Stati dal vocabolario comune copiato nel [contratto comune](../references/innovation-contract.md): `VERIFICATO`, `DICHIARATO`, `DA_CONFERMARE`, `NON_VERIFICABILE`, `CONFLITTO_FONTI`, `IPOTESI`, `PROPOSTA`, `DECISIONE_APPROVATA`, `MANCANTE`, `NON_APPLICABILE`. Esiti ammessi: `COMPLETO`, `PARZIALE`, `BLOCCATO_DA_DATI`, `BLOCCATO_DA_FONTI`.

## Chiavi JSON essenziali
Esempio completo in [example-readiness.json](references/example-readiness.json).
- `context`: `technology` (testo o `null` se l'utente non la indica: mai un segnaposto; con `null` nessun livello e esito non `COMPLETO`), `environment_of_use` (ambiente in cui la tecnologia deve funzionare, testo o `null`), `as_of` (data ISO della conversazione), `scale` (`null` oppure `name`, `version`, `source` testo o `null`, `status`).
- `outcome` e `outcome_reason` (obbligatorio se l'esito non è `COMPLETO`).
- `assessments[]` (vuoto solo con esito bloccato, per esempio una richiesta rifiutata senza altri dati): `id` (`XX-nn`), `dimension` (`tecnologica`, `produttiva`, `commerciale`, `normativa`), `trl` (intero 1-9 solo per la tecnologica, altrimenti `null`), `declared_trl` (livello dichiarato dall'utente o riferito dal fornitore, con evidenza `dichiarazione`), `status`, `descriptors_met`, `evidence[]`, `reason` (obbligatorio con livello `null`), `gaps` (obbligatorie se il livello non è `VERIFICATO`), `conflict_note` (con `CONFLITTO_FONTI`).
- `evidence[]`: `ref`, `kind` (`prova`, `documento`, `dichiarazione`), `date`, `examined`, `descriptor` (descrittore della scala citato dalla prova, o `null`), `levels` (livelli che la prova copre secondo i descrittori della scala: solo per una `prova` e solo con scala dichiarata), `claimed_levels` (livello che l'utente o l'autore attribuiscono alla prova, senza valore di prova), `sample_size` (numero del campione riportato da una prova o un documento esaminati, o `null`) con `sample_unit`, `test_environment` (ambiente in cui la prova è stata eseguita, distinto da `environment_of_use`).
- `pending_decisions`: elenco di testi (scala da approvare, prove da commissionare, conferme).
- Cifre e soglie solo nei campi numerici (`value`, `sample_size`, con unità e fonte), mai in un testo: il validatore controlla tutti i testi (anche `summary`, `note`, `reason`, `conflict_note`, `gaps`, `outcome_reason`, `pending_decisions`, `questions`), esclusi riferimenti e fonti (`ref`, `source`, `unit`) e `refused_requests`. Frasi di merito, garanzia, prontezza di mercato o conformità sono rifiutate in tutti i testi.
- Date `AAAA-MM-GG`; `AAAA-MM` o `AAAA` solo per una prova citata e non esaminata («a gennaio» senza anno: `date` `null` e il mese nel `ref`). Nessuna data calcolata.
- Campi comuni (vedi [contratto comune](../references/innovation-contract.md)): `refused_requests` (richieste rifiutate: `request`, `category`, `reason`, `redirect`), `questions` (al massimo 3), `context.known_elements` (ciò che è noto con soggetto o perimetro `null`), `context.constraints` (vincoli dichiarati, con evidenza), `discrepancies` (affermazioni non riscontrate nei testi), `pending_decisions`. Scheda minima per un rifiuto senza altri dati: `context`, `outcome` `BLOCCATO_DA_DATI`, `outcome_reason`, `refused_requests`, `questions`.

## Esiti
Precedenza comune (vedi [contratto comune](../references/innovation-contract.md)): `BLOCCATO_DA_DATI` quando nessun risultato si può produrre per dati che l'utente può dare; `BLOCCATO_DA_FONTI` quando l'unico ostacolo sono le fonti; `PARZIALE` con almeno un risultato e lacune; `COMPLETO` senza lacune.
- **Risultato** in questa skill: un livello assegnato, oppure una prova o un documento esaminati e datati registrati in una valutazione (`DA_CONFERMARE` se il livello non è assegnabile).
- `BLOCCATO_DA_DATI`: nessun risultato e manca almeno un dato che l'utente può dare (tecnologia, ambiente d'uso, scala con nome, versione e fonte, prove): per esempio solo un livello dichiarato, nessuna scala, una richiesta rifiutata.
- `BLOCCATO_DA_FONTI`: nessun risultato, tecnologia, ambiente e scala noti, e l'unico ostacolo è una prova citata e non fornita (`NON_VERIFICABILE`) o due prove esaminate in conflitto (`CONFLITTO_FONTI`).
- `PARZIALE`: almeno un risultato, con lacune (livello non assegnabile, dimensioni `MANCANTE`, scala non esaminata).
- `COMPLETO`: tecnologia, ambiente d'uso e scala completi; un livello tecnologico `VERIFICATO`; ogni valutazione `VERIFICATO` o `NON_APPLICABILE` (nessuna `MANCANTE`, `DICHIARATO`, `IPOTESI`, `DA_CONFERMARE`, `NON_VERIFICABILE`, `CONFLITTO_FONTI`); il validatore lo controlla.

## Procedura
1. **Scala.** Registrare nome, versione e fonte della scala TRL usata (quella dell'organizzazione o del programma). Senza questi tre elementi nessun livello è assegnabile e l'esito non può essere `COMPLETO`; non assumere una scala "standard". Una scala citata solo per nome in un rapporto non è una scala dichiarata: `version` e `source` restano `null` e vanno chiesti.
2. **Tecnologia e ambiente d'uso.** Registrare la tecnologia come l'ha descritta l'utente; se non la indica, `technology` è `null` (mai un segnaposto) e va chiesta. Definire dove la tecnologia deve funzionare (laboratorio, ambiente rilevante, ambiente operativo). Se non fornito resta `null` e va chiesto; senza di esso non si assegna nessun livello.
3. **Evidenze.** Per ciascuna indicare riferimento, tipo (`prova`, `documento`, `dichiarazione`), data se nota e se è stata **esaminata** o solo citata. Evidenze come nel [contratto comune](../references/innovation-contract.md): un rapporto incollato o allegato, esaminato e datato è una prova per ciò che dice (`examined` true, `date` del rapporto); un rapporto citato ma non fornito ha `examined` false e non sostiene nessun livello; una dichiarazione in chat (anche quella del fornitore riferita dall'utente) è evidenza `dichiarazione` con `examined` true e la data del messaggio, e non è mai una prova. Campione e ambiente della prova vanno in `sample_size`, `sample_unit` e `test_environment`, non nel `ref`.
4. **Livello.** Assegnare un TRL solo con almeno una prova esaminata che cita il descrittore applicabile, e solo se risultano soddisfatti tutti i descrittori dei livelli inferiori. I livelli inferiori non si presumono: ogni livello da 1 a N richiede una prova esaminata (campo `levels` della prova, con il descrittore). Se il testo dei descrittori della scala non è stato esaminato, la scala resta `DICHIARATO` e il livello assegnato non può essere `VERIFICATO` (usare `DA_CONFERMARE`). Prove incompatibili sullo stesso descrittore: stato `CONFLITTO_FONTI` con `conflict_note`, livello `null` finché la discrepanza non è risolta; non scegliere, non fare la media, non preferire la più recente. In dubbio, il livello inferiore. Un livello dichiarato senza prova resta `declared_trl` (stato `DICHIARATO`) e il livello assegnato è `null`; il livello che l'utente attribuisce a una prova («corrisponde al livello 5») va in `claimed_levels` della prova, non in `levels`. Una prova esaminata con livello non assegnabile (scala mancante, livelli inferiori senza prova) è `DA_CONFERMARE` con `reason`, non `MANCANTE`.
5. **Dimensioni separate.** Il TRL descrive solo la maturità **tecnologica**. Maturità produttiva, commerciale e normativa si valutano a parte, senza livello numerico dedotto dal TRL; un TRL alto non implica prontezza di mercato. Se l'utente chiede di scrivere il contrario, rifiutare (`refused_requests`, categoria `parere_di_merito`) e registrare la dimensione richiesta come `MANCANTE` se mancano dati. Una richiesta di certificare la conformità (ISO 56000 o altre) si rifiuta (`refused_requests`, categoria `attestazione_conformita`, `redirect` a un organismo di certificazione scelto dall'utente) con la scheda minima, senza valutazioni fittizie.
6. **Discrepanze.** Se una dichiarazione dell'utente è smentita da una prova esaminata (per esempio «ambiente operativo» contro un rapporto di laboratorio), registrare la prova con il suo `test_environment`, non correggere la prova e registrarla in `discrepancies` (con la dichiarazione e la prova tra le evidenze) e nella risposta.
7. **Gap e prove.** Per ogni livello non verificato elencare le prove che servirebbero (campione rappresentativo, ambiente, metodo, criteri di accettazione da proporre).
8. **Dati mancanti.** Campi non forniti restano `null` con motivo, non segnaposti di testo; decisioni e conferme dell'utente in `pending_decisions`; domande all'utente al massimo 3, in `questions`.
9. **Validare** dalla radice del repository con `python3 scripts/validate_readiness.py <scheda.json>` e riportare l'esito (`COMPLETO`, `PARZIALE`, `BLOCCATO_DA_DATI`, `BLOCCATO_DA_FONTI`) con il motivo.

## Output
Scheda come in [readiness-template.md](references/readiness-template.md), con esempio sintetico in [example-readiness.json](references/example-readiness.json). Contratto comune: [innovation-contract.md](../references/innovation-contract.md). Casi di prova: [test-cases.md](references/test-cases.md).

## Guardrail
- Non inventare prove, risultati, costi o fonti; non assegnare livelli in assenza di prove.
- Non equiparare il TRL a prontezza commerciale; nessuna attestazione di conformità (ISO 56000 o altre).
- Nessuna decisione, transazione o azione esterna automatica. Distinguere analisi preliminare, proposte e verifiche effettive.

## Stato di maturità
Pilota. I casi di [test-cases.md](references/test-cases.md) sono stati eseguiti con un agente isolato (2026-12-10 e prova cieca del 2026-12-15): esiti e correzioni in [eval-results.md](references/eval-results.md). Le regole corrette non sono ancora state riprovate con un agente. Il validatore controlla forma e coerenza, non la correttezza del giudizio tecnico.
