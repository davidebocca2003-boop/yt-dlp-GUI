# Changelog

## Su main, dopo la 1.1.1

Queste modifiche sono nel sorgente di `main`.

### Coda

- **Accoda video** è accanto a **Scarica**. I video già analizzati compaiono con il loro titolo e puoi accodarli anche mentre sono in corso altri download.
- La coda conserva i link in attesa o da riprovare, insieme alle impostazioni scelte. I link aggiunti con i cookie del browser restano nella finestra corrente.
- **Pulisci completati** rimuove le voci concluse dalla lista. I file restano nella cartella di destinazione.

### Opzioni di download

- I preset nominati salvano modalità, qualità, formato, cartella e altre opzioni di download.
- Le playlist possono essere raccolte in cartelle dedicate, con i video numerati in ordine.
- Puoi scegliere il formato finale, scaricare i sottotitoli nelle lingue che ti servono e salvare i metadati in JSON o incorporarli nel file.

### Interfaccia e affidabilità

- Aprire di nuovo il collegamento porta in primo piano la finestra già aperta.
- La casella **Solo il video del link (per playlist)** chiarisce quando usare l’opzione. Il README mostra la finestra aggiornata e raccoglie le istruzioni tecniche in sezioni richiudibili.
- L’app verifica i link prima di passarli a yt-dlp e tiene le cartelle delle playlist dentro la destinazione scelta. Per gli errori più comuni, indica come riprovare.

## 1.1.1

- Aggiunto un pacchetto `.deb` da aprire con il gestore pacchetti.
- Aggiunti i link diretti al `.deb` e allo ZIP. Lo ZIP permette di installare l’app nel proprio account.
- Entrambi i file sono accompagnati da un checksum SHA-256.

## 1.1.0

- **Incolla** riconosce più link negli appunti e apre la coda con la lista già compilata.
- La coda salta le richieste identiche ancora in attesa. Puoi riaccodare lo stesso link con un altro formato.
- La barra di avanzamento indica quale link è in corso.
- La finestra e il titolo della release mostrano la versione **1.1**.

## 0.2.0

- Introdotta la coda per video e playlist, con un link per riga.
- Le selezioni già analizzate conservano qualità, modalità audio o video ed elementi spuntati.
- I download partono in ordine. Puoi interrompere la coda, riprenderla e ritentare i link falliti.

## 0.1.0

Prima versione di Scarica video per Linux.

- Analisi di video e playlist, con miniature e selezione degli elementi.
- Qualità rilevate tramite yt-dlp e modalità **Solo audio**, con conversione in MP3 se FFmpeg è disponibile.
- Cookie del browser facoltativi e aggiornamento di yt-dlp e Deno dall’app.
- Installer per l’utente corrente, con collegamento sulla Scrivania e voce nel menu delle applicazioni.
