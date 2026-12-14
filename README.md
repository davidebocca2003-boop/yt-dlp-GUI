# gui-dlp

gui-dlp is a Linux desktop app for yt-dlp. Use it to pick videos from a playlist, save audio on its own, or put several links in a queue. The queue retains unfinished downloads when the app is closed, except for entries using browser cookies.

**[Download gui-dlp for Linux](https://github.com/davidebocca2003-boop/yt-dlp-GUI/releases/latest)**

![gui-dlp showing a playlist and its download queue](assets/screenshot.png)

## Download and install

**Debian or Ubuntu.** Open the `.deb` with the package manager. Once installed, **gui-dlp** appears in the application menu. [Download the .deb](https://github.com/davidebocca2003-boop/yt-dlp-GUI/releases/latest/download/gui-dlp-linux.deb)

**Desktop shortcut.** Extract the release ZIP and run the installer from the extracted folder. On Debian or Ubuntu, install the dependencies first if needed. [Download the ZIP](https://github.com/davidebocca2003-boop/yt-dlp-GUI/releases/latest/download/gui-dlp-linux.zip)

```bash
sudo apt install python3 python3-gi gir1.2-gtk-3.0 xdg-user-dirs
/usr/bin/python3 install.py
```

If the package manager reports that a higher-numbered build is already installed, run `sudo apt install --allow-downgrades ./gui-dlp-linux.deb` from the directory containing the downloaded file.

In gui-dlp, use **Update downloader** to install or update yt-dlp. MP3 conversion and merging separate streams require FFmpeg (`sudo apt install ffmpeg`). To switch between English and Italian, change **Language** and reopen the app.

[Current release](https://github.com/davidebocca2003-boop/yt-dlp-GUI/releases/latest) · [SHA-256 checksums](https://github.com/davidebocca2003-boop/yt-dlp-GUI/releases/latest/download/SHA256SUMS) · [Changelog](CHANGELOG.md)

## Download from a web player

Paste a YouTube link, a playlist, or a public page with a web player in the same box. Use **Analyze** to see the available formats, then download directly or add the link to the queue. Choose **Audio only** to keep just the audio.

The [source ZIP](https://github.com/davidebocca2003-boop/yt-dlp-GUI/archive/refs/heads/main.zip) includes automatic stream detection for pages yt-dlp cannot read directly. It uses Firefox in the background to detect streams such as HLS and DASH. On Debian-based systems, install Firefox and run `sudo apt install nodejs node-ws ffmpeg` to enable it. Browser detection supports public streams without DRM. Subtitles depend on the stream, and JSON metadata export is unavailable for browser-detected links.

## Development

Run `xvfb-run -a /usr/bin/python3 -m unittest discover -s tests -v` and `node --test tests/test_stream_capture.js`. The integration tests use local samples, including HLS and DASH served to Firefox.

Built around [yt-dlp](https://github.com/yt-dlp/yt-dlp). [Codex](https://openai.com/codex/) assisted with the code, tests, and documentation.
