# Scarica video

Mi serviva un modo per usare yt-dlp senza tornare al terminale ogni volta. Questa è la finestra che ne è uscita. Ci incolli un link, vedi cosa contiene e scegli se scaricarlo subito o metterlo in coda.

**[Scarica per Linux (.deb)](https://github.com/davidebocca2003-boop/yt-dlp-GUI/releases/latest/download/Scarica-video-Linux.deb)** · [Scarica lo ZIP](https://github.com/davidebocca2003-boop/yt-dlp-GUI/releases/latest/download/Scarica-video-Linux.zip)

![La finestra di Scarica video con una playlist aperta e la coda in basso](assets/screenshot.png)

### Come la uso

Incollo un link e premo **Analizza**. Se è una playlist, spunto i video che mi interessano. A volte mi basta l’audio. In quel caso scelgo **Solo audio** prima di scaricare.

Quando ho parecchi link, li metto in **Accoda link…**, uno per riga, e poi faccio partire **Scarica coda**. In **Opzioni e preset…** posso salvare un formato e una cartella da riusare, scaricare i sottotitoli o tenere ogni playlist nella sua cartella.

<details>
<summary>Installazione</summary>

**Debian e Ubuntu.** Apri il file `.deb` con il gestore pacchetti. Dopo l’installazione trovi **Scarica video** nel menu delle applicazioni. Da terminale puoi usare `sudo apt install ./Scarica-video-Linux.deb` dalla cartella del file.

**Collegamento sulla Scrivania.** Estrai lo ZIP e avvia `/usr/bin/python3 install.py` dalla cartella estratta. Se ti mancano le dipendenze su Debian o Ubuntu, installale con `sudo apt install python3 python3-gi gir1.2-gtk-3.0 xdg-user-dirs`.

Lo ZIP da `main` si installa allo stesso modo e contiene anche le modifiche successive alla release 1.1.1, come il ripristino della coda quando riapri la finestra. [Scarica il sorgente da main](https://github.com/davidebocca2003-boop/yt-dlp-GUI/archive/refs/heads/main.zip) · [Checksum della release](https://github.com/davidebocca2003-boop/yt-dlp-GUI/releases/latest/download/SHA256SUMS)

</details>

<details>
<summary>Se un download si blocca</summary>

Se yt-dlp è vecchio o manca, prova **Aggiorna motore**. Su Linux x86-64 e ARM64 può scaricare yt-dlp e Deno. Se ti serve MP3 o vuoi unire audio e video separati, installa FFmpeg con `sudo apt install ffmpeg` e riapri l’app.

Se il sito richiede l’accesso, puoi scegliere i cookie di un browser in cui hai già aperto la sessione. Le voci accodate con i cookie restano nella finestra corrente. [Guida PO Token di yt-dlp](https://github.com/yt-dlp/yt-dlp/wiki/PO-Token-Guide)

Apri **Dettagli** per vedere il messaggio d’errore. Se lo riporti in una segnalazione, togli eventuali dati personali. [Segnalazioni su GitHub](https://github.com/davidebocca2003-boop/yt-dlp-GUI/issues)

</details>

<details>
<summary>Sorgente e test</summary>

```bash
/usr/bin/python3 app.py
/usr/bin/python3 -m unittest discover -s tests -v
```

Per i test della finestra serve un display GTK o `xvfb-run`. [Changelog](CHANGELOG.md)

</details>

Grazie a chi mantiene yt-dlp, Deno e FFmpeg. Per il codice, i test e il README mi sono fatto aiutare da Codex di OpenAI. [yt-dlp](https://github.com/yt-dlp/yt-dlp) · [Deno](https://github.com/denoland/deno) · [FFmpeg](https://ffmpeg.org/) · [Codex](https://openai.com/codex/)
