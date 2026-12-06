# gui-dlp

A Linux desktop app for yt-dlp. Paste a link to preview a video or playlist, choose the quality, and download it now or add it to the queue. The app can also save audio, subtitles, and metadata.

![gui-dlp showing a playlist and its download queue](assets/screenshot.png)

## Install

On Debian or Ubuntu, open the [gui-dlp .deb](https://github.com/davidebocca2003-boop/yt-dlp-GUI/releases/latest/download/gui-dlp-linux.deb) with the package manager. If a 1.1.x package is already installed, use `sudo apt install --allow-downgrades ./gui-dlp-linux.deb` from the directory containing the downloaded file.

For a user-local installation with a desktop shortcut, extract the [release ZIP](https://github.com/davidebocca2003-boop/yt-dlp-GUI/releases/latest/download/gui-dlp-linux.zip). On Debian or Ubuntu, install the dependencies and run the installer from the extracted folder. [Download the source ZIP](https://github.com/davidebocca2003-boop/yt-dlp-GUI/archive/refs/heads/main.zip)

```bash
sudo apt install python3 python3-gi gir1.2-gtk-3.0 xdg-user-dirs
/usr/bin/python3 install.py
```

Open **gui-dlp** from the desktop or application menu. To switch between English and Italian, change **Language** and reopen the app.

Use **Update downloader** to install or update yt-dlp. MP3 conversion and merging separate streams require FFmpeg (`sudo apt install ffmpeg`).

[Releases](https://github.com/davidebocca2003-boop/yt-dlp-GUI/releases) · [Changelog](CHANGELOG.md)

Built around [yt-dlp](https://github.com/yt-dlp/yt-dlp). [Codex](https://openai.com/codex/) assisted with the code, tests, and documentation.
