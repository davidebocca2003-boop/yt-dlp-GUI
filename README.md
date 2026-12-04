# Scarica video

Una piccola app per usare **yt-dlp** dalla Scrivania di Linux. Incolli un link, guardi l’anteprima e scegli cosa tenere. Se hai diversi video, li metti in coda e fai partire tutto insieme.

[Scarica il pacchetto .deb](https://github.com/davidebocca2003-boop/yt-dlp-GUI/releases/latest/download/Scarica-video-Linux.deb) · [Scarica lo ZIP](https://github.com/davidebocca2003-boop/yt-dlp-GUI/releases/latest/download/Scarica-video-Linux.zip) · [Ultime modifiche su main](https://github.com/davidebocca2003-boop/yt-dlp-GUI/archive/refs/heads/main.zip)

![Scarica video con una playlist aperta e due video in coda](assets/screenshot.png)

## Installazione

Su **Debian e Ubuntu**, apri il `.deb` con il gestore pacchetti. Dopo l’installazione trovi **Scarica video** nel menu. Se usi il terminale, dalla cartella del file puoi eseguire `sudo apt install ./Scarica-video-Linux.deb`.

Per avere il collegamento sulla **Scrivania**, o per provare le modifiche già su `main`, estrai lo ZIP corrispondente e lancia `/usr/bin/python3 install.py` dalla cartella estratta. Se mancano le dipendenze su Debian o Ubuntu, installale prima con questo comando.

```bash
sudo apt install python3 python3-gi gir1.2-gtk-3.0 xdg-user-dirs
```

Per controllare i file della release, scarica anche i [checksum SHA-256](https://github.com/davidebocca2003-boop/yt-dlp-GUI/releases/latest/download/SHA256SUMS).

## Un video o una coda

Incolla un link e premi **Analizza**. Puoi scegliere la qualità, passare a **Solo audio** o spuntare alcuni video della playlist. La casella **Solo il video del link (per playlist)** serve quando il link indica un video specifico dentro una playlist e vuoi prendere soltanto quello.

Premi **Scarica** per partire subito o **Accoda video** per tenerlo da parte. Con **Accoda link…** puoi incollare anche una lista, un link per riga. **Scarica coda** li elabora in ordine e puoi aggiungerne altri nel frattempo. Nella copia da `main` ritrovi i lavori in sospeso quando riapri l’app, eccetto quelli aggiunti con i cookie del browser.

In **Opzioni e preset…** puoi scegliere il formato finale, scaricare sottotitoli nelle lingue che ti servono o salvare i metadati. Puoi anche lasciare che l’app crei una cartella per ogni playlist. Se usi spesso la stessa combinazione di qualità, formato e destinazione, salvala come preset.

## Se qualcosa si blocca

- **Il sito ha smesso di rispondere.** Prova **Aggiorna motore**, che scarica yt-dlp e Deno su Linux x86-64 e ARM64. Se serve l’accesso, puoi scegliere i cookie di un browser in cui hai già aperto la sessione. L’app non li esporta in un file. [Guida PO Token di yt-dlp](https://github.com/yt-dlp/yt-dlp/wiki/PO-Token-Guide)
- **Manca la conversione o una qualità più alta.** Installa FFmpeg con `sudo apt install ffmpeg` e riapri la finestra. Serve anche per unire video e audio separati e incorporare i metadati.
- **Un link è fallito.** Usa **Riprova errori** o apri **Dettagli**. Se vuoi segnalare il problema, indica la distribuzione e la versione dell’app e rimuovi i dati personali dal messaggio. [Segnalazioni su GitHub](https://github.com/davidebocca2003-boop/yt-dlp-GUI/issues)

## Sorgente e test

```bash
/usr/bin/python3 app.py
/usr/bin/python3 -m unittest discover -s tests -v
```

I test funzionano senza contattare YouTube. Per quelli della finestra serve un display GTK o `xvfb-run`. [Changelog](CHANGELOG.md)

## Crediti

Grazie a chi mantiene yt-dlp, Deno e FFmpeg. Ho usato Codex di OpenAI come assistente per il codice, i test e la documentazione. [yt-dlp](https://github.com/yt-dlp/yt-dlp) · [Deno](https://github.com/denoland/deno) · [FFmpeg](https://ffmpeg.org/) · [Codex](https://openai.com/codex/)
