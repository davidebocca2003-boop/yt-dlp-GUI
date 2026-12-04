# Changelog

## Aggiornamenti su main per la 1.1.1

- Il pulsante **Accoda video** è accanto a **Scarica**. I video analizzati sono riconoscibili dal titolo e puoi accodarli anche mentre la coda è in corso.
- I link vengono validati prima di essere passati a yt-dlp. I nomi delle playlist vengono confinati alla cartella di destinazione e gli errori comuni spiegano come riprovare.

- Preset nominati per riusare destinazione, qualità, modalità e opzioni di download.
- Cartelle per playlist, sottotitoli per lingua, metadati JSON o incorporati e scelta del formato finale.

- La coda conserva sul computer i link in attesa o da riprovare. Le richieste con cookie del browser restano nella finestra corrente.
- Aprire di nuovo il collegamento porta in primo piano la finestra già aperta.
- **Pulisci completati** toglie dalla coda le voci concluse, lasciando i file scaricati nella destinazione.

## 1.1.1

- Pacchetto `.deb` per installare l’app dal gestore pacchetti di Linux Mint, Ubuntu e Debian.
- Link diretti alla versione più recente. Rimane disponibile lo ZIP per l’installazione nel proprio account.
- Entrambi i file sono accompagnati da un checksum SHA-256.

## 1.1.0

- **Incolla** riconosce più link negli appunti e apre la coda con i link già compilati.
- La coda salta le richieste identiche ancora in attesa. Lo stesso link può essere accodato con un formato diverso.
- Durante lo scaricamento la barra indica quale link è in corso.
- La finestra e il titolo della release mostrano la versione **1.1**.

## 0.2.0

- Coda di download per più link a video e playlist, con inserimento di un link per riga.
- Le selezioni già analizzate conservano qualità, traccia audio e video spuntati.
- I download partono in ordine. Puoi interrompere la coda, riprenderla o ritentare i link falliti.

## 0.1.0

Prima versione di Scarica video per Linux.

- Analisi di link a video e playlist, con miniature e selezione degli elementi.
- Qualità rilevate tramite yt-dlp e modalità Solo audio, con conversione in MP3 se FFmpeg è disponibile.
- Scelta facoltativa dei cookie del browser e aggiornamento di yt-dlp e Deno dall’app.
- Installazione per l’utente corrente, con icona sulla Scrivania e voce nel menu delle applicazioni.

Il pacchetto contiene il sorgente e l’installer. Per le dipendenze e i primi passi, consulta il README.
