# Scarica video

![Icona di Scarica video](assets/scarica-video.png)

Una piccola interfaccia Linux per usare yt-dlp dalla Scrivania. Incolli un link, dai un’occhiata alla miniatura e scegli cosa salvare. Puoi prendere un singolo video, spuntarne alcuni da una playlist o mettere più link in coda, anche in modalità **Solo audio**.

![Finestra di Scarica video con una playlist di prova e la coda aperta](assets/screenshot.png)

## Scarica

- **[Pacchetto .deb per Debian e Ubuntu](https://github.com/davidebocca2003-boop/yt-dlp-GUI/releases/latest/download/Scarica-video-Linux.deb)**. Apri il file con il gestore pacchetti e poi cerca **Scarica video** nel menu. Da terminale, puoi usare `sudo apt install ./Scarica-video-Linux.deb` dalla cartella del file.
- **[ZIP con collegamento sulla Scrivania](https://github.com/davidebocca2003-boop/yt-dlp-GUI/releases/latest/download/Scarica-video-Linux.zip)**. Estrai lo ZIP ed esegui `/usr/bin/python3 install.py` dalla cartella estratta. Se avevi installato l’app così, usa lo stesso metodo per aggiornare anche il collegamento.
- **[Sorgente aggiornato da main](https://github.com/davidebocca2003-boop/yt-dlp-GUI/archive/refs/heads/main.zip)**. Include le modifiche successive alla release 1.1.1. Si installa allo stesso modo dello ZIP.

Se installi dallo ZIP o da sorgente, su Debian e Ubuntu puoi aggiungere le dipendenze di sistema con `sudo apt install python3 python3-gi gir1.2-gtk-3.0 xdg-user-dirs`. Se il desktop chiede di autorizzare il collegamento, scegli **Consenti avvio** o apri l’app dal menu. Per i pacchetti della release è disponibile anche il [file dei checksum SHA-256](https://github.com/davidebocca2003-boop/yt-dlp-GUI/releases/latest/download/SHA256SUMS).

## Un video o tutta una lista

1. **Per scegliere cosa scaricare**, incolla il link e premi **Analizza**. Se è una playlist, spunta i video che ti interessano. Scegli una qualità o passa a **Solo audio**, poi premi **Scarica** oppure **Accoda video**.
2. **Per accodare più link**, premi **Accoda link…** e incollali uno per riga. Funziona anche con **Incolla** quando gli appunti contengono più link. L’app usa la modalità e la cartella selezionate, con la migliore qualità disponibile.
3. **Per far partire la lista**, premi **Scarica coda**. I link vengono elaborati in ordine. Puoi aggiungere altri link mentre la coda scarica. Per quelli già analizzati, la lista mostra il titolo. Se uno fallisce, gli altri proseguono e puoi ritentare con **Riprova errori**.

Nella copia aggiornata da `main`, la coda ricorda i link in attesa o da riprovare anche dopo la chiusura. I link accodati con i cookie del browser restano nella finestra corrente. **Pulisci completati** rimuove le righe dalla coda lasciando i file nella cartella di destinazione.

## Opzioni e preset

Apri **Opzioni e preset…** per scegliere il formato del file, salvare sottotitoli o metadati e raggruppare le playlist in cartelle. Puoi salvare con un nome le opzioni, la cartella, la modalità e la qualità selezionata. **Usa preset** le riapplica ai prossimi download, mentre quelli già in coda conservano le proprie impostazioni.

- **Formato**. Scegli il formato originale, un contenitore video come MP4 o MKV, oppure un formato audio come MP3 o FLAC. La conversione richiede FFmpeg.
- **Sottotitoli**. Scegli se includere anche quelli automatici e indica le lingue, per esempio `it,en`. L’app salva i sottotitoli disponibili in file separati.
- **Metadati**. Puoi salvare un file JSON oppure incorporare i metadati nel file multimediale con FFmpeg.
- **Cartelle per playlist**. Ogni playlist ha una cartella chiamata `Playlist - nome` e i video sono numerati. I video singoli restano nella destinazione scelta.

## Se qualcosa si blocca

Se yt-dlp manca o è datato, premi **Aggiorna motore**. Su Linux x86-64 e ARM64 l’app può scaricare yt-dlp e Deno dalle release ufficiali. Per unire i flussi video e audio o convertire in MP3, installa FFmpeg con `sudo apt install ffmpeg` e riapri la finestra.

Se un sito richiede l’accesso, puoi scegliere di usare i cookie di un browser in cui hai già aperto la sessione e poi ripetere l’analisi. L’app non esporta i cookie in un file. Se YouTube richiede un PO Token, c’è la [guida di yt-dlp](https://github.com/yt-dlp/yt-dlp/wiki/PO-Token-Guide).

Per una [segnalazione su GitHub](https://github.com/davidebocca2003-boop/yt-dlp-GUI/issues), indica la distribuzione, la versione dell’app e il messaggio che trovi in **Dettagli**. Prima di incollarlo, togli eventuali dati personali.

## Sorgente e test

```bash
/usr/bin/python3 app.py
/usr/bin/python3 -m unittest discover -s tests -v
```

I test non contattano YouTube. Per quelli della finestra serve un display GTK o `xvfb-run`. Le modifiche sono nel [changelog](CHANGELOG.md). Quando cambia `VERSION`, GitHub Actions esegue i test e pubblica il pacchetto Debian e lo ZIP.

## Crediti

Grazie a chi mantiene [yt-dlp](https://github.com/yt-dlp/yt-dlp), [Deno](https://github.com/denoland/deno) e [FFmpeg](https://ffmpeg.org/). Ho usato [Codex di OpenAI](https://openai.com/codex/) come assistente per il codice, i test e la documentazione.
