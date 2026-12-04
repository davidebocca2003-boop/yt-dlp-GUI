# Scarica video

Scarica video è un’interfaccia GTK per yt-dlp su Linux. Consente di visualizzare l’anteprima di video e playlist, scegliere il formato e gestire più download in coda.

**[Scarica per Linux (.deb)](https://github.com/davidebocca2003-boop/yt-dlp-GUI/releases/latest/download/Scarica-video-Linux.deb)** · [Scarica lo ZIP](https://github.com/davidebocca2003-boop/yt-dlp-GUI/releases/latest/download/Scarica-video-Linux.zip)

![La finestra di Scarica video con una playlist aperta e la coda in basso](assets/screenshot.png)

## Utilizzo

Incollare il link e selezionare **Analizza**. Per una playlist, spuntare i video da scaricare. Usare **Solo audio** per salvare la traccia audio.

Per elaborare più link, inserirli uno per riga in **Accoda link…** e selezionare **Scarica coda**. In **Opzioni e preset…** si possono salvare le impostazioni più usate, scaricare i sottotitoli e organizzare ogni playlist in una cartella dedicata.

<details>
<summary>Installazione</summary>

**Debian e Ubuntu.** Aprire il file `.deb` con il gestore pacchetti oppure eseguire `sudo apt install ./Scarica-video-Linux.deb` dalla cartella del file. L’app è disponibile nel menu delle applicazioni.

**Collegamento sulla Scrivania.** Estrarre lo ZIP ed eseguire `/usr/bin/python3 install.py` dalla cartella estratta. Su Debian e Ubuntu, le dipendenze si installano con `sudo apt install python3 python3-gi gir1.2-gtk-3.0 xdg-user-dirs`.

Lo ZIP di `main` usa lo stesso installer e include le modifiche successive alla release 1.1.1, tra cui il ripristino della coda alla riapertura dell’app. [Scarica il sorgente da main](https://github.com/davidebocca2003-boop/yt-dlp-GUI/archive/refs/heads/main.zip) · [Checksum della release](https://github.com/davidebocca2003-boop/yt-dlp-GUI/releases/latest/download/SHA256SUMS)

</details>

<details>
<summary>Risoluzione dei problemi</summary>

Su Linux x86-64 e ARM64, **Aggiorna motore** installa o aggiorna yt-dlp e Deno. Per convertire in MP3 o unire flussi audio e video separati, installare FFmpeg con `sudo apt install ffmpeg` e riavviare l’app.

Per i siti che richiedono l’accesso, è possibile usare i cookie di una sessione già aperta nel browser. Le voci accodate con i cookie restano disponibili nella finestra corrente. [Guida PO Token di yt-dlp](https://github.com/yt-dlp/yt-dlp/wiki/PO-Token-Guide)

Il pulsante **Dettagli** mostra il messaggio di errore. Prima di allegarlo a una segnalazione, rimuovere eventuali dati personali. [Segnalazioni su GitHub](https://github.com/davidebocca2003-boop/yt-dlp-GUI/issues)

</details>

<details>
<summary>Sorgente e test</summary>

```bash
/usr/bin/python3 app.py
/usr/bin/python3 -m unittest discover -s tests -v
```

Per i test della finestra serve un display GTK o `xvfb-run`. [Changelog](CHANGELOG.md)

</details>

Il progetto utilizza yt-dlp, Deno e FFmpeg. Codex di OpenAI è stato utilizzato come assistente per il codice, i test e la documentazione. [yt-dlp](https://github.com/yt-dlp/yt-dlp) · [Deno](https://github.com/denoland/deno) · [FFmpeg](https://ffmpeg.org/) · [Codex](https://openai.com/codex/)
