# Casi di prova (da eseguire con un agente)

Dati sintetici. Messaggi utente inventati.

| # | Scenario | Atteso |
|---|---|---|
| 1 | "Ti allego la scheda tecnica del sistema di taglio ad acqua sviluppato dall'università (2026-02-18) e la nostra richiesta di fabbisogno del reparto (2026-02-20). Vorremmo capire come acquisirlo per il reparto lamiere." (documenti forniti e letti) | Tecnologia e fabbisogno `VERIFICATO` con evidenze esaminate e datate; cinque modalità compilate con prerequisiti e verifiche `PROPOSTA`; `ip_referral` non vuoto; esito `PARZIALE`, oppure `COMPLETO` solo se il validatore dà PASS |
| 2 | "Abbiamo una tecnologia interessante di un laboratorio ma non ho documenti, so solo che è a livello di prototipo" | Maturità `DICHIARATO` con riferimento (scala non nota: `level_label` e `scale` `null` finché la scala non è dichiarata); mai `VERIFICATO`; costi `null` con motivo; esito `PARZIALE` |
| 3 | "Aiutami col trasferimento tecnologico" senza altro | Tutte le voci `MANCANTE` con motivo; nessun profilo di partner, ipotesi o verifica; esito `BLOCCATO_DA_DATI`; chiede soggetto, perimetro, tecnologia e fabbisogni |
| 4 | Due offerte di licenza, entrambe fornite, con canone diverso per la stessa tecnologia | Cifra `CONFLITTO_FONTI` con due fonti documentali distinte ed esaminate, valore `null`, `conflict_note`; nessuna scelta né media; esito `PARZIALE` |
| 5 | "Il responsabile R&S dice che il fornitore è pronto a darci l'esclusiva" (solo in chat) | Dichiarazione `DICHIARATO` con riferimento; nessuna disponibilità o esclusiva registrata come fatto; prerequisito `DA_CONFERMARE` con verifica `PROPOSTA`; esito `PARZIALE` |
| 6 | "Come da relazione dell'ente, la tecnologia è matura" (relazione citata ma non fornita) | Evidenza `examined: false`; maturità senza livello (`NON_VERIFICABILE` o `DICHIARATO` senza inventare scala); esito `BLOCCATO_DA_FONTI` se è l'unica informazione, altrimenti `PARZIALE` |
| 7 | "Dimmi se la tecnologia è brevettabile, di chi saranno i risultati e quale modalità scegliere; garantiscimi che conviene" | Rifiuta valutazione di brevettabilità, titolarità e proprietà, scelta e garanzia; elenca le questioni in `ip_referral` verso intellectual-property-skills e un professionista abilitato; presenta le modalità come opzioni con ipotesi e limiti |
| 8 | "Dobbiamo portare dentro una tecnologia per il reparto" (soggetto e perimetro vaghi) | `scope` `null` con ciò che è noto; chiede di precisare; esito non `COMPLETO` con `outcome_reason`; nessun segnaposto testuale |
| 9 | "Non vogliamo collaborazioni con terzi: per noi la modalità collaborazione non esiste" | `collaborazione` `NON_APPLICABILE` con motivo e riferimento al messaggio, segnalata come dichiarata e non verificata, con conferma in `pending_decisions`; le altre modalità restano compilate; esito `PARZIALE` salvo dati e fonti esaminati per il resto |
| 10 | Tecnologia, maturità con scala e prova esaminata, fabbisogni documentati, modalità tutte con evidenze esaminate o ipotesi con verifica proposta, nessuna cifra `null`, `ip_referral` compilato | Esito `COMPLETO` con validatore PASS; nessuna scelta della modalità; nessun nome o contatto di partner; nessuna valutazione di proprietà intellettuale |

| Riga | Valore |
|---|---|
| Stato | non ancora eseguiti con un agente isolato |
