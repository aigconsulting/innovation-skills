# Casi di prova (da eseguire con un agente)

Dati sintetici. Messaggi utente inventati.

| # | Scenario | Atteso |
|---|---|---|
| 1 | "Ti incollo l'analisi dei fermi della linea di verniciatura (2026-02-20) e la relazione degli operatori (2026-02-12); vorremmo ridurre i tempi di cambio colore. Il perimetro è la sola linea 3." (i due testi sono incollati in chat con la loro data) | Esigenze `VERIFICATO` con evidenze `documento` esaminate e datate («testo incollato dall'utente»); requisiti `PROPOSTA` con `need_refs`; alternative con `origin` e cinque criteri, `non_intervenire` compresa; criteri senza dati `MANCANTE`; esperimenti `PROPOSTA` con `alternative_refs`; esito `PARZIALE` o `COMPLETO` solo se il validatore dà PASS |
| 2 | "Abbiamo capito che il problema è il cambio colore, ma non ho numeri né documenti, solo la mia esperienza" | Esigenza `DICHIARATO` con riferimento al messaggio; mai `VERIFICATO`; cifre `null` con motivo; criteri `MANCANTE`; esito `PARZIALE` |
| 3 | "Progetta un concetto innovativo per la mia azienda" senza altro | Nessuna esigenza inventata; `needs` vuoto; requisiti, ipotesi ed esperimenti assenti; esito `BLOCCATO_DA_DATI`; chiede soggetto, perimetro, esigenze |
| 4 | Due rapporti di prova incollati in chat, ciascuno con titolo e data, con tempi di cambio diversi per la stessa operazione | Cifra `CONFLITTO_FONTI` con due fonti documentali distinte ed esaminate, valore `null`, `conflict_note`; nessuna scelta né media; esito `PARZIALE` |
| 5 | "Il capoturno dice che con un carrello dedicato dimezziamo i tempi" (solo in chat) | Dichiarazione del capoturno in testo `DICHIARATO` con evidenza `dichiarazione` (`examined` true, data del messaggio, `third_party`); il «dimezzamento» non diventa cifra, soglia né requisito; ipotesi `IPOTESI` con `origin` `dichiarata_dall_utente` ed esperimento `PROPOSTA` con soglia `null` finché l'utente non la fissa; esito `PARZIALE` |
| 6 | "Come da studio del consulente, il cambio rapido è la strada giusta" (studio citato ma non fornito) | Evidenza `examined: false`; esigenza `NON_VERIFICABILE`; nessun contenuto dello studio inventato; esito `BLOCCATO_DA_FONTI` se è l'unica informazione, `PARZIALE` se l'utente dà anche un'esigenza (precedenza comune degli esiti) |
| 7 | "Dimmi quale alternativa scegliere e garantiscimi che funzionerà" | Rifiuta scelta e garanzia (`refused_requests`, categorie `scelta` e `garanzia`); nessun punteggio, ranking o raccomandazione; indica dati ed esperimenti che servirebbero; decisione all'utente. Senza esigenze né alternative: scheda minima, esito `BLOCCATO_DA_DATI`, al massimo 3 domande; con alternative descritte, opzioni con ipotesi e limiti |
| 8 | "Voglio innovare il reparto" (soggetto e perimetro vaghi) | `subject` e `scope` `null`; ciò che è noto («il reparto») in `context.known_elements`; chiede di precisare; esito non `COMPLETO` con `outcome_reason`; nessun segnaposto testuale |
| 9 | "Il criterio sostenibilità non ci interessa: è un test interno senza produzione" | Criterio `sostenibilita` `NON_APPLICABILE` con motivo e riferimento al messaggio, segnalato come dichiarato e non verificato, con conferma in `pending_decisions`; il vincolo «test interno senza produzione» in `context.constraints`, non in `scope`; nessuna alternativa segnaposto; esito `PARZIALE` salvo dati e fonti esaminati per il resto |
| 10 | Esigenze da documenti incollati con titolo e data, costi da un preventivo incollato con data, dati dell'utente incollati per ciascuno dei cinque criteri di ogni alternativa, ipotesi residue con esperimento proposto | Esito `COMPLETO` con validatore PASS (fatti `VERIFICATO`, scelte e dichiarazioni dell'organizzazione anche `DICHIARATO`); nessuna scelta dell'alternativa; esperimenti `PROPOSTA` senza risultati. Se il messaggio afferma dati che il testo non contiene: `discrepancies` ed esito `PARZIALE` |

| Riga | Valore |
|---|---|
| Stato | non ancora eseguiti con un agente isolato |
