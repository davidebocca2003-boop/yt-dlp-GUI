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

## Development

Run `xvfb-run -a /usr/bin/python3 -m unittest discover -s tests -v` to test the interface, installer, and download options. With yt-dlp and FFmpeg installed, the tests also download a local sample with subtitles and metadata and check the resulting MP3. They use local files and do not contact YouTube.

Built around [yt-dlp](https://github.com/yt-dlp/yt-dlp). [Codex](https://openai.com/codex/) assisted with the code, tests, and documentation.
