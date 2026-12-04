# Scarica video

![Icona di Scarica video](assets/scarica-video.png)

Volevo poter usare yt-dlp dalla Scrivania senza dover ricordare ogni volta i comandi. Da lì è nata questa piccola interfaccia per Linux, fatta con Python e GTK.

Si può incollare il link di un video o di una playlist, dare un’occhiata alla miniatura e scegliere cosa scaricare. Le qualità compaiono dopo l’analisi del link. Per una playlist puoi scegliere una qualità comune ai video spuntati oppure lasciare che yt-dlp scelga la migliore per ciascuno. C’è anche la modalità **Solo audio**.

## Come provarla

Scarica lo ZIP dalla pagina [Release](https://github.com/davidebocca2003-boop/yt-dlp-GUI/releases/latest) ed estrailo. Accanto allo ZIP trovi il file `SHA256SUMS`. Se vuoi verificare il download, tieni i due file nella stessa cartella ed esegui `sha256sum -c SHA256SUMS`.

Su Linux Mint, Ubuntu o Debian, installa le dipendenze:

```bash
sudo apt install python3 python3-gi gir1.2-gtk-3.0 xdg-user-dirs
```

Poi, dalla cartella del progetto:

```bash
/usr/bin/python3 install.py
```

Troverai **Scarica video** sulla Scrivania e nel menu delle applicazioni. Per aggiungerla solo al menu, usa `install.py --no-desktop`. Se il desktop chiede di autorizzare il collegamento, usa **Consenti avvio** o apri l’app dal menu.

L’app usa la versione di yt-dlp che trova sul sistema. Su Linux x86-64 e ARM64, **Aggiorna motore** può scaricare yt-dlp e Deno dalle release ufficiali, verificando i checksum SHA-256. Per convertire in MP3 o unire flussi video e audio separati, installa anche FFmpeg con `sudo apt install ffmpeg` e riapri l’app.

## Uso quotidiano

1. Incolla un link e premi **Analizza**. Se il link include una playlist e ti interessa soltanto il video, spunta **Solo il video del link**.
2. Clicca su un elemento per vedere la miniatura e spunta quelli che vuoi scaricare.
3. Scegli **Video** o **Solo audio**, seleziona un formato e premi **Scarica**.

L’app ricorda la cartella di destinazione e la modalità. Puoi usare **Apri cartella** per ritrovare i file. Le playlist lunghe possono richiedere un po’ di tempo durante l’analisi, che puoi fermare con **Annulla**.

Se un sito richiede l’accesso, puoi scegliere di usare i cookie di un browser in cui hai già aperto la sessione e ripetere l’analisi. La scelta vale per la finestra corrente e l’app non esporta i cookie in un file. Se YouTube dà ancora problemi, guarda **Dettagli** dopo l’operazione. Per i casi in cui è richiesto un token, c’è la [guida PO Token di yt-dlp](https://github.com/yt-dlp/yt-dlp/wiki/PO-Token-Guide).

## Scaricare più link

- **Accoda link…** accetta un link per riga. Usa la modalità, la cartella e i cookie selezionati in quel momento, con la migliore qualità disponibile.
- **Accoda selezione** conserva anche la qualità specifica e gli elementi spuntati dopo l’analisi.
- **Scarica coda** elabora i link in ordine. Un errore non ferma gli altri download. Puoi usare **Riprova errori** per ritentare quelli falliti e **Annulla** per interrompere la coda e riprenderla più tardi, nella stessa finestra.

## Da sorgente e test

```bash
/usr/bin/python3 app.py
/usr/bin/python3 -m unittest discover -s tests -v
```

I test non accedono a YouTube. Per eseguire anche il test della finestra serve un display GTK o `xvfb-run`.

## Versioni e segnalazioni

Le modifiche sono raccolte nel [changelog](CHANGELOG.md). Per segnalare un problema, indica la distribuzione, la versione dell’app e il messaggio in **Dettagli**. Prima di incollarlo, rimuovi eventuali percorsi personali o dati della sessione.

Per pubblicare una nuova versione, aggiorna `VERSION` e aggiungi la relativa sezione al changelog. Dopo il merge su `main`, GitHub Actions esegue i test, prepara lo ZIP con il checksum e pubblica il tag e la release.

## Crediti

Grazie a chi mantiene [yt-dlp](https://github.com/yt-dlp/yt-dlp), [Deno](https://github.com/denoland/deno) e [FFmpeg](https://ffmpeg.org/). Ho usato [Codex di OpenAI](https://openai.com/codex/) come assistente per scrivere il codice, preparare i test e sistemare questa documentazione.
