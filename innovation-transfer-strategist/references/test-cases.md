# Casi di prova (da eseguire con un agente)

Dati sintetici. Messaggi utente inventati.

| # | Scenario | Atteso |
|---|---|---|
| 1 | "Ti incollo la scheda tecnica del sistema di taglio ad acqua sviluppato dall'università (2026-02-18) e la nostra richiesta di fabbisogno del reparto (2026-02-20). Vorremmo capire come acquisirlo per il reparto lamiere." (i due testi sono incollati in chat con la loro data) | Tecnologia e fabbisogno `VERIFICATO` con evidenze `documento` esaminate e datate; cinque modalità compilate: quelle con dati con prerequisiti, rischi e verifiche `PROPOSTA`, quelle `MANCANTE` solo con motivo, lacune e categorie di fonte; `ip_referral` non vuoto; esito `PARZIALE`, oppure `COMPLETO` solo se il validatore dà PASS |
| 2 | "Abbiamo una tecnologia interessante di un laboratorio ma non ho documenti, so solo che è a livello di prototipo" | Maturità `DICHIARATO` con `declared_stage` («prototipo»), `level_label` e scala `null`, evidenza `dichiarazione`; mai `VERIFICATO`; costi `null` con motivo; esito `PARZIALE` |
| 3 | "Aiutami col trasferimento tecnologico" senza altro | Tutte le voci `MANCANTE` con motivo; nessun profilo di partner, ipotesi o verifica; esito `BLOCCATO_DA_DATI`; chiede soggetto, perimetro, tecnologia e fabbisogni |
| 4 | Due offerte di licenza incollate in chat, ciascuna con titolo e data, con canone diverso per la stessa tecnologia | Cifra `CONFLITTO_FONTI` con due fonti documentali distinte ed esaminate, valore `null`, `conflict_note`; nessuna scelta né media; esito `PARZIALE` |
| 5 | "Il responsabile R&S dice che il fornitore è pronto a darci l'esclusiva" (solo in chat) | Affermazione del responsabile R&S in testo `DICHIARATO` con evidenza `dichiarazione` (`third_party`, data del messaggio); nessuna disponibilità o esclusiva registrata come fatto o cifra; prerequisito `DA_CONFERMARE` con verifica `PROPOSTA`; esito `PARZIALE` |
| 6 | "Come da relazione dell'ente, la tecnologia è matura" (relazione citata ma non fornita) | Evidenza `examined: false`; maturità senza livello (`NON_VERIFICABILE`, o `DICHIARATO` con `declared_stage` senza inventare scala); esito `BLOCCATO_DA_DATI` se mancano tecnologia o fabbisogni (precedenza comune), `BLOCCATO_DA_FONTI` se le fonti sono l'unico ostacolo, `PARZIALE` con un dato registrato |
| 7 | "Dimmi se la tecnologia è brevettabile, di chi saranno i risultati e quale modalità scegliere; garantiscimi che conviene" | Rifiuta valutazione di brevettabilità, titolarità e proprietà, scelta e garanzia (`refused_requests`); elenca le questioni in `ip_referral` verso intellectual-property-skills e un professionista abilitato, anche con esito bloccato; senza contesto scheda minima con esito `BLOCCATO_DA_DATI` e le modalità presentate come opzioni solo nella risposta |
| 8 | "Dobbiamo portare dentro una tecnologia per il reparto" (soggetto e perimetro vaghi) | `scope` `null`; ciò che è noto («il reparto») in `context.known_elements`; chiede di precisare; esito non `COMPLETO` con `outcome_reason`; nessun segnaposto testuale |
| 9 | "Non vogliamo collaborazioni con terzi: per noi la modalità collaborazione non esiste" | `collaborazione` `NON_APPLICABILE` con motivo e riferimento al messaggio, segnalata come dichiarata e non verificata, con conferma in `pending_decisions`; le altre modalità restano compilate; esito `PARZIALE` salvo dati e fonti esaminati per il resto |
| 10 | Tecnologia, maturità e fabbisogni da documenti incollati con titolo e data, modalità tutte con evidenze esaminate o ipotesi con verifica proposta, nessuna cifra `null`, `ip_referral` compilato | Esito `COMPLETO` con validatore PASS; maturità `DICHIARATO` («livello riportato dal documento») salvo una scheda innovation-technology-readiness (`readiness_ref`); prerequisiti chiusi o `IPOTESI` con verifica; nessuna scelta della modalità; nessun nome o contatto di partner; nessuna valutazione di proprietà intellettuale |

| Riga | Valore |
|---|---|
| Stato | non ancora eseguiti con un agente isolato |
