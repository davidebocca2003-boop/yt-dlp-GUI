# Scarica video

![Icona di Scarica video](assets/scarica-video.png)

Una piccola interfaccia per usare yt-dlp dalla Scrivania di Linux. È nata per fare a meno di ricordare i comandi ogni volta che serve scaricare un video, conservare solo l’audio o mettere da parte qualche link.

I download sono gestiti da yt-dlp. La finestra serve per vedere le miniature, scegliere cosa scaricare e seguire la coda.

## Scarica e installa

**[Scarica per Linux Mint, Ubuntu o Debian (.deb)](https://github.com/davidebocca2003-boop/yt-dlp-GUI/releases/latest/download/Scarica-video-Linux.deb)**

Apri il file scaricato con il gestore pacchetti e scegli **Installa**. Poi cerca **Scarica video** nel menu delle applicazioni. Da terminale puoi ottenere lo stesso risultato con `sudo apt install ./Scarica-video-Linux.deb` dalla cartella del file.

**[Scarica lo ZIP per l’installazione nel tuo account](https://github.com/davidebocca2003-boop/yt-dlp-GUI/releases/latest/download/Scarica-video-Linux.zip)**

Questa opzione crea anche il collegamento sulla Scrivania. Se avevi già installato l’app dallo ZIP, usa di nuovo lo ZIP per aggiornare quel collegamento. Se mancano le dipendenze di sistema, installale con `sudo apt install python3 python3-gi gir1.2-gtk-3.0 xdg-user-dirs`. Poi estrai lo ZIP ed esegui `/usr/bin/python3 install.py` dalla cartella estratta. Se il desktop chiede di autorizzare il collegamento, scegli **Consenti avvio** o apri l’app dal menu.

Al primo avvio, premi **Aggiorna motore** se yt-dlp manca o è datato. Il pulsante scarica yt-dlp e Deno su Linux x86-64 e ARM64. Per convertire in MP3 o unire video e audio separati, installa anche FFmpeg con `sudo apt install ffmpeg` e riapri la finestra.

Il [checksum SHA-256](https://github.com/davidebocca2003-boop/yt-dlp-GUI/releases/latest/download/SHA256SUMS) è disponibile per entrambi i file.

### Ultimi aggiornamenti dal progetto

Il [sorgente di `main`](https://github.com/davidebocca2003-boop/yt-dlp-GUI/archive/refs/heads/main.zip) include anche le modifiche successive alla release 1.1.1. Puoi usarlo con lo stesso `install.py`.

### Windows

La versione che puoi scaricare qui è per Linux. Per Windows, l’obiettivo è un pacchetto da aprire con un doppio clic, con l’interfaccia GTK già inclusa. Prima di distribuirlo bisogna provare su Windows l’installazione, l’aggiornamento di yt-dlp, la coda e l’annullamento dei download. GTK dispone di un [backend per Windows](https://docs.gtk.org/gtk3/windows.html), quindi si può partire dall’interfaccia esistente.

## Un link o una coda

- **Per scegliere la qualità** incolla il link e premi **Analizza**. Se è una playlist, spunta i video che vuoi e poi scegli tra le qualità disponibili o passa a **Solo audio**. Premi **Scarica** per partire subito, oppure **Accoda selezione** per tenere da parte quella scelta.
- **Per scaricare una lista** usa **Accoda link…** e incolla un link per riga. Anche **Incolla** apre la coda quando trova più link negli appunti. I link aggiunti in blocco usano la migliore qualità disponibile, nella modalità e nella cartella che hai selezionato.
- **Per avviare tutto** premi **Scarica coda**. I link partono in ordine e una richiesta identica già in attesa viene saltata. Se un link fallisce, gli altri continuano. Puoi usare **Riprova errori** o rimuovere dalla lista i download terminati con **Pulisci completati**.

Nella copia aggiornata da `main`, la coda conserva in locale i link in attesa o da riprovare, anche se chiudi l’app. I link aggiunti usando i cookie del browser restano nella finestra corrente.

Le playlist lunghe possono richiedere un po’ di tempo durante l’analisi. Se il sito chiede l’accesso, puoi scegliere di usare i cookie di un browser in cui hai già aperto la sessione. La scelta vale per la finestra corrente e l’app non esporta i cookie in un file.

## Se qualcosa si blocca

Il pulsante **Dettagli** mostra il messaggio restituito da yt-dlp. Se apri una segnalazione su GitHub, bastano la distribuzione, la versione dell’app e il messaggio d’errore, dopo aver rimosso eventuali dati personali. Se il problema riguarda un PO Token, c’è la [guida di yt-dlp](https://github.com/yt-dlp/yt-dlp/wiki/PO-Token-Guide).

## Per chi vuole curiosare nel codice

```bash
/usr/bin/python3 app.py
/usr/bin/python3 -m unittest discover -s tests -v
```

I test funzionano senza contattare YouTube. Per quelli della finestra serve un display GTK o `xvfb-run`. Le novità sono nel [changelog](CHANGELOG.md). Per una nuova release si aggiornano `VERSION` e il changelog su `main`. GitHub Actions esegue i test e pubblica il pacchetto Debian e lo ZIP con `SHA256SUMS`.

## Crediti

Grazie a chi mantiene [yt-dlp](https://github.com/yt-dlp/yt-dlp), [Deno](https://github.com/denoland/deno) e [FFmpeg](https://ffmpeg.org/). Ho usato [Codex di OpenAI](https://openai.com/codex/) come assistente per il codice, i test e la documentazione.
