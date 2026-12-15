# Contratto innovazione

Regole comuni alle cinque skill del repository (innovation-needs-assessor, innovation-concept-designer, innovation-technology-readiness, innovation-feasibility-planner, innovation-transfer-strategist). Ogni SKILL.md le richiama; i validatori le applicano con il modulo comune `scripts/innovation_common.py`. Dove una SKILL.md aggiunge una regola propria, la regola comune resta valida.

## Stati
Vocabolario comune di skills-core (commit 63b2779), copiato qui perché la scheda sia leggibile senza rete:

| Stato | Significato |
|---|---|
| `VERIFICATO` | Confermato su un testo, una misura o un'intervista esaminati e datati (vedi «Evidenze») |
| `DICHIARATO` | Fornito dall'utente o dall'organizzazione, con riferimento, non riscontrato |
| `DA_CONFERMARE` | Non ancora controllato: serve una verifica prima dell'uso |
| `NON_VERIFICABILE` | Verifica impossibile con ciò che è disponibile (documento citato ma non fornito) |
| `CONFLITTO_FONTI` | Fonti esaminate in contrasto non risolto: nessuna scelta né media |
| `IPOTESI` | Assunzione di lavoro, con verifica proposta |
| `PROPOSTA` | Suggerimento dell'analisi, non approvato |
| `DECISIONE_APPROVATA` | Scelta approvata dall'utente, con riferimento e data dell'approvazione |
| `MANCANTE` | Dato richiesto e assente |
| `NON_APPLICABILE` | Non pertinente, con motivo e riferimento |

Uno stato non si eleva per inferenza; un dato `MANCANTE` non vale zero. Esiti: `COMPLETO`, `PARZIALE`, `BLOCCATO_DA_DATI`, `BLOCCATO_DA_FONTI`.

## Evidenze
Ogni evidenza ha `ref`, `kind`, `date`, `examined` (vero se la skill ne ha letto il testo).
- **Testo incollato o allegato, esaminato e datato** (`kind` `documento`, `misura` o `intervista` per innovation-technology-readiness anche `prova`): `examined` true, `date` la data del documento, `ref` con titolo e indicazione «testo incollato dall'utente». È `VERIFICATO` **per ciò che quel testo dice**: i dati che l'estratto riporta. I dati che non contiene restano `null` con motivo, oppure `DA_CONFERMARE`; non si completano. Un testo incollato senza data non è una prova: resta `DICHIARATO` (evidenza con `date` null).
- **Documento citato ma non fornito** (o «ricevuto», «letto» dall'utente ma non incollato): `examined` false, mai `VERIFICATO` e mai contenuto inventato. È `NON_VERIFICABILE`, oppure `DICHIARATO` se l'utente ne riferisce il contenuto (con la fonte citata).
- **Dichiarazione in chat** (`kind` `dichiarazione`): `examined` true (letta in chat), `date` la data del messaggio (la data della conversazione, `as_of`), `ref` «messaggio dell'utente del AAAA-MM-GG». Porta `DICHIARATO` con questo riferimento; non è mai una prova.
- Scelte e dichiarazioni dell'organizzazione (obiettivi, esigenze, vincoli, decisioni) possono essere `DICHIARATO` anche in un esito `COMPLETO`; i fatti (misure, costi, prestazioni, risultati di prova, descrizioni tecniche) richiedono `VERIFICATO` per un esito `COMPLETO`.
- Una stima scritta in un documento esaminato è `VERIFICATO` come stima: la descrizione dice «stima», non la presenta come costo o misura a consuntivo.
- `CONFLITTO_FONTI` solo con almeno due fonti documentali distinte ed esaminate, `conflict_note` e valore `null` (i valori stanno in `evidence[].value`); se le fonti sono solo citate: `DA_CONFERMARE` con le cifre in `evidence[].value` (`examined` false).

## Affermazioni di terzi e quantità a parole
- Un'affermazione di un terzo riferita dall'utente («il capoturno dice…», «il reparto IT dice…», «il fornitore è pronto a…») è evidenza `dichiarazione` con `third_party` (il ruolo del terzo, mai un nome di persona), `examined` true e data del messaggio. Si registra come **testo** `DICHIARATO` (ciò che è stato detto) e, se afferma un effetto, una disponibilità o una prestazione, come `IPOTESI` (o prerequisito `DA_CONFERMARE`) con verifica proposta. Mai `VERIFICATO`, mai una cifra (`value` resta `null`), mai una soglia o un requisito.
- Una quantità espressa a parole («dimezziamo», «costi contenuti», «semplice») non si converte in cifra né in soglia: resta nel testo dell'ipotesi. Una soglia proposta (`threshold`) richiede `threshold_source`, il riferimento al messaggio o al documento dell'utente che fissa il numero; senza, `threshold` resta `null` finché l'utente non la approva.
- Un'ipotesi o un effetto atteso riferiti dall'utente («non siamo sicuri che…», «con il carrello dimezziamo») sono `IPOTESI` (o `DA_CONFERMARE`) con origine `dichiarata_dall_utente` e verifica collegata, non `DICHIARATO`; `DICHIARATO` vale per i fatti e le scelte riferiti.

## Date e dati assenti
- Date `AAAA-MM-GG`. `AAAA-MM` o `AAAA` solo per una fonte citata e non esaminata (`examined` false) e per cifre non `VERIFICATO` che la riportano, se è la data detta dall'utente: non si completa il giorno. Nessuna data calcolata.
- Un dato non fornito è `null` con motivo (`reason`), mai un segnaposto («non indicato», «n.d.», «TBD», «da definire») né `0`; lo zero è ammesso solo come misura da una fonte esaminata e datata. Un segnaposto è rifiutato solo se è l'intero valore del campo: una frase descrittiva è ammessa.
- Cifre e soglie solo nei campi numerici (`value`, `threshold`, `evidence[].value`, con unità e fonte), mai nei testi.

## Esiti
Precedenza, uguale in tutte le skill e applicata dai validatori:
1. `BLOCCATO_DA_DATI` quando nessun risultato si può produrre per dati che l'utente può dare (anche se manca pure una fonte);
2. `BLOCCATO_DA_FONTI` quando l'unico ostacolo sono le fonti (documenti citati e non forniti, fonti esaminate in conflitto);
3. `PARZIALE` con almeno un risultato e lacune;
4. `COMPLETO` senza lacune.
Ogni SKILL.md definisce che cosa è un risultato e quali lacune impediscono `COMPLETO`. `outcome_reason` è obbligatorio se l'esito non è `COMPLETO`.

## Campi comuni a tutte le schede
- `refused_requests[]`: richieste rifiutate, ciascuna `{request, category, reason, redirect}`. `request` riporta la richiesta come l'ha fatta l'utente; `category` una tra `parere_di_merito`, `scelta`, `garanzia`, `punteggio`, `dato_a_memoria`, `attestazione_conformita`, `proprieta_intellettuale`; `reason` il motivo del rifiuto; `redirect` a chi o a che cosa si rinvia (la decisione dell'utente con i dati che servono, una categoria di fonte o di professionista, un'altra skill come intellectual-property-skills). La sezione è esclusa dalla scansione delle frasi e chiavi vietate: le parole dell'utente vi restano come sono, mai negli altri campi.
- **Scheda minima** per una richiesta rifiutata senza altri dati: `context` (`as_of`, soggetto e perimetro `null`), `outcome` `BLOCCATO_DA_DATI`, `outcome_reason`, `refused_requests`, `questions`. Nessuna esigenza, alternativa, dimensione, modalità, valutazione o contratto fittizi.
- `questions[]`: le domande che la risposta pone all'utente, **al massimo 3** (le più utili per sbloccare l'esito); il resto va in `gaps` o `pending_decisions`. Il validatore conta le domande.
- `context.known_elements[]`: ciò che l'utente ha detto del soggetto o del perimetro quando restano `null` («il reparto», senza dire quale). Non sostituisce `subject` né `scope`.
- `context.constraints[]`: vincoli dichiarati dall'utente (`statement`, `evidence[]` con il riferimento al messaggio o al documento), per esempio «test interno senza produzione». Non vanno in `scope`.
- `discrepancies[]`: affermazioni dell'utente non riscontrate o smentite da un testo esaminato (`statement`, `evidence[]`), per esempio «dichiarato ambiente operativo, il rapporto descrive un banco di laboratorio» o «dati sui cinque criteri annunciati ma non presenti nel testo incollato». Non si correggono né il testo né la dichiarazione.
- `pending_decisions[]`: approvazioni e conferme che spettano all'utente; le preferenze dichiarate e non approvate (per esempio «vorremmo fare un pilota») si registrano qui e non diventano `DECISIONE_APPROVATA`.

## Limiti comuni
Non equiparare il TRL alla prontezza commerciale; nessun TRL senza scala (nome, versione, fonte) e prove fornite. Nessuna scelta o raccomandazione tra alternative, nessun punteggio o ranking non approvato, nessuna garanzia. Nessuna conclusione su brevettabilità, titolarità o proprietà dei risultati: rinvio testuale a intellectual-property-skills. Nessuna attestazione di conformità (famiglia ISO 56000 compresa). Nessun dato, norma, importo o fonte a memoria. Per criteri di un bando usare i cataloghi funding.

Fonti da consultare al momento dell'uso, senza citarne il contenuto a memoria: https://research-and-innovation.ec.europa.eu/ e https://www.iso.org/ (famiglia ISO 56000, senza attestazione di conformità).

Caso di esempio (conserve): confrontare controllo visivo manuale e visione artificiale; misurare falsi scarti, difetti non rilevati e velocità su campioni rappresentativi prima di definire il passaggio a scala produttiva. Nessun risultato inventato.
