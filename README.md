# Scarica video

![Icona di Scarica video](assets/scarica-video.png)

Una piccola interfaccia per usare yt-dlp dalla Scrivania di Linux. È nata per fare a meno di ricordare i comandi ogni volta che serve scaricare un video, conservare solo l’audio o mettere da parte qualche link.

La versione attuale è la **1.1**. I download sono gestiti da yt-dlp. La finestra serve per vedere le miniature, scegliere cosa scaricare e seguire la coda.

## Come provarla

Scarica lo ZIP dalla pagina [Release](https://github.com/davidebocca2003-boop/yt-dlp-GUI/releases/latest) ed estrailo. Su Linux Mint, Ubuntu o Debian, installa queste dipendenze.

```bash
sudo apt install python3 python3-gi gir1.2-gtk-3.0 xdg-user-dirs
```

Dalla cartella estratta, esegui `/usr/bin/python3 install.py`. Troverai **Scarica video** sulla Scrivania e nel menu delle applicazioni. Se preferisci solo la voce di menu, aggiungi `--no-desktop`. Se il desktop chiede di autorizzare il collegamento, scegli **Consenti avvio** o apri l’app dal menu.

L’app usa yt-dlp se lo trova già. Il pulsante **Aggiorna motore** può installare yt-dlp e Deno dalle release ufficiali su Linux x86-64 e ARM64. Per convertire in MP3 o unire video e audio separati, installa anche FFmpeg con `sudo apt install ffmpeg` e riapri la finestra.

## Un link o una coda

- **Per scegliere la qualità** incolla il link e premi **Analizza**. Se è una playlist, spunta i video che vuoi e poi scegli tra le qualità disponibili o passa a **Solo audio**. Premi **Scarica** per partire subito, oppure **Accoda selezione** per tenere da parte quella scelta.
- **Per scaricare una lista** usa **Accoda link…** e incolla un link per riga. Anche **Incolla** apre la coda quando trova più link negli appunti. I link aggiunti in blocco usano la migliore qualità disponibile, nella modalità e nella cartella che hai selezionato.
- **Per avviare tutto** premi **Scarica coda**. I link partono in ordine e una richiesta identica già in attesa viene saltata. Se un link fallisce, gli altri continuano. Puoi usare **Riprova errori** o interrompere e riprendere la coda nella stessa finestra.

Le playlist lunghe possono richiedere un po’ di tempo durante l’analisi. Se il sito chiede l’accesso, puoi scegliere di usare i cookie di un browser in cui hai già aperto la sessione. La scelta vale per la finestra corrente e l’app non esporta i cookie in un file.

## Se qualcosa si blocca

Il pulsante **Dettagli** mostra il messaggio restituito da yt-dlp. Se apri una segnalazione su GitHub, bastano la distribuzione, la versione dell’app e il messaggio d’errore, dopo aver rimosso eventuali dati personali. Se il problema riguarda un PO Token, c’è la [guida di yt-dlp](https://github.com/yt-dlp/yt-dlp/wiki/PO-Token-Guide).

## Per chi vuole curiosare nel codice

```bash
/usr/bin/python3 app.py
/usr/bin/python3 -m unittest discover -s tests -v
```

I test funzionano senza contattare YouTube. Per quelli della finestra serve un display GTK o `xvfb-run`. Le novità sono nel [changelog](CHANGELOG.md). Per una nuova release si aggiornano `VERSION` e il changelog su `main`. GitHub Actions esegue i test e pubblica lo ZIP con il relativo `SHA256SUMS`.

## Crediti

Grazie a chi mantiene [yt-dlp](https://github.com/yt-dlp/yt-dlp), [Deno](https://github.com/denoland/deno) e [FFmpeg](https://ffmpeg.org/). Ho usato [Codex di OpenAI](https://openai.com/codex/) come assistente per il codice, i test e la documentazione.
