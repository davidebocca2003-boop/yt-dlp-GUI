# gui-dlp

gui-dlp is a GTK interface for yt-dlp on Linux. It can preview videos and playlists, select download formats, and manage several downloads in a queue.

**[Download the current source ZIP](https://github.com/davidebocca2003-boop/yt-dlp-GUI/archive/refs/heads/main.zip)** · [Published releases](https://github.com/davidebocca2003-boop/yt-dlp-GUI/releases)

![gui-dlp in English with a playlist open and the download queue below](assets/screenshot.png)

## Install on Linux

On Debian or Ubuntu, install the system dependencies, then run the installer from the extracted source folder.

```bash
sudo apt install python3 python3-gi gir1.2-gtk-3.0 xdg-user-dirs
/usr/bin/python3 install.py
```

Open **gui-dlp** from the desktop or the application menu. Select **English** or **Italiano** from the language menu and reopen the app to apply the setting.

The current source ZIP includes the new name and language selector. The published 1.1.1 packages carry the earlier branding. The `.deb` can be installed from the package manager. [1.1.1 release files](https://github.com/davidebocca2003-boop/yt-dlp-GUI/releases/tag/v1.1.1)

## Use gui-dlp

- Paste a link and select **Analyze** to review formats and choose videos from a playlist. Use **Audio only** to keep the audio track.
- Use **Queue video** after analysis, or **Queue links…** to paste several links at once, one per line. **Download queue** processes them in order.
- In **Options and presets…**, save settings you reuse, choose an output format, add subtitles or metadata, and organize each playlist in its own folder.

Pending queue entries are restored when the app reopens. Entries added with browser cookies remain available for the current session.

<details>
<summary>Troubleshooting</summary>

**Update downloader** installs or updates yt-dlp and Deno on Linux x86-64 and ARM64. For MP3 conversion or merging separate audio and video streams, install FFmpeg with `sudo apt install ffmpeg` and reopen the app.

For sites that require sign-in, gui-dlp can use an existing browser session. [yt-dlp PO Token guide](https://github.com/yt-dlp/yt-dlp/wiki/PO-Token-Guide)

The **Details** button shows the error message. Remove personal data before attaching it to a report. [Report an issue](https://github.com/davidebocca2003-boop/yt-dlp-GUI/issues)

</details>

<details>
<summary>Source and tests</summary>

```bash
/usr/bin/python3 app.py
/usr/bin/python3 -m unittest discover -s tests -v
```

The interface tests require a GTK display or `xvfb-run`. [Changelog](CHANGELOG.md)

</details>

gui-dlp uses yt-dlp, Deno, and FFmpeg. OpenAI Codex assisted with the code, tests, and documentation. [yt-dlp](https://github.com/yt-dlp/yt-dlp) · [Deno](https://github.com/denoland/deno) · [FFmpeg](https://ffmpeg.org/) · [Codex](https://openai.com/codex/)
