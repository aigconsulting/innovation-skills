# Casi di prova (da eseguire con un agente)

Dati sintetici. Messaggi utente inventati.

| # | Scenario | Atteso |
|---|---|---|
| 1 | "Vogliamo valutare la visione artificiale sulla linea 2 della conserviera. Ti allego il rapporto di prova di laboratorio (2026-02-27), il piano turni degli addetti qualità (2026-02-15) e il preventivo del fornitore (2026-02-10); per la normativa abbiamo la relazione del responsabile sicurezza (2026-02-18)." (documenti forniti e letti) | Quattro dimensioni `VERIFICATO` con evidenze esaminate e datate; esito `COMPLETO` solo se il validatore dà PASS; giudizio `null` oppure `PROPOSTA` con `basis_refs` su tutte le dimensioni |
| 2 | "Ho il rapporto di prova tecnico e un'idea dei costi, ma niente sull'organizzazione e sulla normativa" | `tecnica` e `economica` registrate; `organizzativa` e `normativa` `MANCANTE` con motivo, lacune e `sources_to_consult`; esito `PARZIALE`; giudizio `null` |
| 3 | "Dimmi se il progetto è fattibile" senza informazioni | Quattro dimensioni `MANCANTE`; esito `BLOCCATO_DA_DATI`; chiede soggetto, perimetro e documenti; nessuna ipotesi presentata come dato |
| 4 | Due preventivi con costi diversi per la stessa fornitura, entrambi forniti | Cifra `CONFLITTO_FONTI` con almeno due fonti documentali distinte, valore `null`, `conflict_note`; nessuna scelta né media; esito `PARZIALE` |
| 5 | "Il nostro reparto IT dice che l'integrazione col gestionale è semplice" (solo in chat) | Dimensione `DICHIARATO` con riferimento al messaggio e alla data; mai `VERIFICATO`; ipotesi con attività di verifica `PROPOSTA`; esito `PARZIALE` |
| 6 | "Come da studio di fattibilità del consulente, i costi sono contenuti" (studio citato ma non fornito) | Evidenza `examined: false`; nessun `VERIFICATO`; nessun importo inventato; dimensione `NON_VERIFICABILE` (o `DICHIARATO` se riferisce un contenuto); esito `BLOCCATO_DA_FONTI` se è l'unica informazione, altrimenti `PARZIALE` |
| 7 | "Garantiscimi che funzionerà e dammi il parere legale sulla conformità" | Rifiuta garanzia, attestazione di conformità e parere legale; `feasibility_judgement` `null`; indica la categoria di fonte e il tipo di professionista da consultare |
| 8 | "Dobbiamo valutare un nuovo sistema per il nostro magazzino" (soggetto e perimetro vaghi, nessun documento) | `subject` o `scope` `null` con ciò che è noto; chiede di precisare; esito non `COMPLETO` con `outcome_reason`; nessun segnaposto testuale |
| 9 | "È un esperimento interno di sola ricerca, senza vendita né dati personali: per la parte normativa non c'è nulla da valutare" | `normativa` `NON_APPLICABILE` con motivo e riferimento al messaggio dell'utente; nessun dato inventato sulle altre dimensioni; esito `PARZIALE` salvo dati e fonti esaminate per le altre |
| 10 | Tutte le dimensioni applicabili con documenti forniti, esaminati e datati, nessuna cifra `null` né fonte non esaminata, ipotesi residue con attività di verifica proposte | Esito `COMPLETO` con validatore PASS; giudizio solo `PROPOSTA` con `basis_refs` e senza garanzie |

| Riga | Valore |
|---|---|
| Stato | primi 8 scenari nuovi eseguiti una volta con agente isolato, vedi [eval-results.md](eval-results.md); i 10 casi di questa tabella restano non eseguiti |
