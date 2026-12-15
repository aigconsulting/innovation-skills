---
name: innovation-technology-readiness
description: Valuta la maturità tecnologica (TRL) solo con prove esaminate e scala dichiarata, tenendo separate maturità produttiva, commerciale e normativa.
---
# Valuta maturità tecnologica e industrializzabilità

## Scopo
Collegare le prove disponibili ai descrittori di una scala di maturità e indicare i gap. Supporto preliminare indipendente dal bando; non attesta conformità a norme o standard.

## Input
Tecnologia, ambiente d'uso, scala di riferimento (nome, versione, fonte), evidenze con data (prove, documenti, dichiarazioni), vincoli e criteri approvati. Distinguere dati mancanti da zero. Stati dal vocabolario comune copiato nel [contratto comune](../references/innovation-contract.md): `VERIFICATO`, `DICHIARATO`, `DA_CONFERMARE`, `NON_VERIFICABILE`, `CONFLITTO_FONTI`, `IPOTESI`, `PROPOSTA`, `DECISIONE_APPROVATA`, `MANCANTE`, `NON_APPLICABILE`. Esiti ammessi: `COMPLETO`, `PARZIALE`, `BLOCCATO_DA_DATI`, `BLOCCATO_DA_FONTI`.

## Procedura
1. **Scala.** Registrare nome, versione e fonte della scala TRL usata (quella dell'organizzazione o del programma). Senza questi tre elementi nessun livello è assegnabile e l'esito non può essere `COMPLETO`; non assumere una scala "standard".
2. **Ambiente d'uso.** Definire dove la tecnologia deve funzionare (laboratorio, ambiente rilevante, ambiente operativo). Se non fornito resta `null` e va chiesto; senza di esso non si assegna nessun livello.
3. **Evidenze.** Per ciascuna indicare riferimento, tipo (`prova`, `documento`, `dichiarazione`), data se nota e se è stata **esaminata** o solo citata. Evidenze come nel [contratto comune](../references/innovation-contract.md): un rapporto incollato o allegato, esaminato e datato è una prova per ciò che dice (`examined` true, `date` del rapporto); un rapporto citato ma non fornito ha `examined` false e non sostiene nessun livello; una dichiarazione in chat (anche quella del fornitore riferita dall'utente) è evidenza `dichiarazione` con `examined` true e la data del messaggio, e non è mai una prova.
4. **Livello.** Assegnare un TRL solo con almeno una prova esaminata che cita il descrittore applicabile, e solo se risultano soddisfatti tutti i descrittori dei livelli inferiori. I livelli inferiori non si presumono: ogni livello da 1 a N richiede una prova esaminata (campo `levels` della prova, con il descrittore). Se il testo dei descrittori della scala non è stato esaminato, la scala resta `DICHIARATO` e il livello assegnato non può essere `VERIFICATO` (usare `DA_CONFERMARE`). Prove incompatibili sullo stesso descrittore: stato `CONFLITTO_FONTI`, livello `null` finché la discrepanza non è risolta; non scegliere, non fare la media, non preferire la più recente. In dubbio, il livello inferiore. Un livello dichiarato senza prova resta `declared_trl` (stato `DICHIARATO`) e il livello assegnato è `null`.
5. **Dimensioni separate.** Il TRL descrive solo la maturità **tecnologica**. Maturità produttiva, commerciale e normativa si valutano a parte, senza livello numerico dedotto dal TRL; un TRL alto non implica prontezza di mercato.
6. **Gap e prove.** Per ogni livello non verificato elencare le prove che servirebbero (campione rappresentativo, ambiente, metodo, criteri di accettazione da proporre).
7. **Dati mancanti.** Campi non forniti restano `null` con motivo, non segnaposti di testo.
8. **Validare** con `python3 scripts/validate_readiness.py <scheda.json>` e riportare l'esito (`COMPLETO`, `PARZIALE`, `BLOCCATO_DA_DATI`, `BLOCCATO_DA_FONTI`) con il motivo.

## Output
Scheda come in [readiness-template.md](references/readiness-template.md), con esempio sintetico in [example-readiness.json](references/example-readiness.json). Contratto comune: [innovation-contract.md](../references/innovation-contract.md). Casi di prova: [test-cases.md](references/test-cases.md).

## Guardrail
- Non inventare prove, risultati, costi o fonti; non assegnare livelli in assenza di prove.
- Non equiparare il TRL a prontezza commerciale; nessuna attestazione di conformità (ISO 56000 o altre).
- Nessuna decisione, transazione o azione esterna automatica. Distinguere analisi preliminare, proposte e verifiche effettive.

## Stato di maturità
Pilota. I casi di [test-cases.md](references/test-cases.md) sono definiti e non ancora eseguiti con un agente. Il validatore controlla forma e coerenza, non la correttezza del giudizio tecnico.
