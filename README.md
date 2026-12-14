# gui-dlp

gui-dlp is a Linux desktop app for yt-dlp. Paste a video, a YouTube playlist, or a supported web player link to see the available formats. Download the video, save just the audio, or add it to the queue.

**[Download gui-dlp for Linux](https://github.com/davidebocca2003-boop/yt-dlp-GUI/releases/latest)** · [Changelog](CHANGELOG.md)

![gui-dlp showing a playlist and its download queue](assets/screenshot.png)

## Install

**Linux Mint, Ubuntu, and Debian.** Open the `.deb` with your package manager and launch **gui-dlp** from the application menu. [Download the DEB](https://github.com/davidebocca2003-boop/yt-dlp-GUI/releases/latest/download/gui-dlp-linux.deb)

**Desktop shortcut.** Extract the ZIP and run the following commands from the extracted folder. The installer adds gui-dlp to your desktop and application menu. [Download the ZIP](https://github.com/davidebocca2003-boop/yt-dlp-GUI/releases/latest/download/gui-dlp-linux.zip)

```bash
sudo apt install python3 python3-gi gir1.2-gtk-3.0 xdg-user-dirs ffmpeg
/usr/bin/python3 install.py
```

Use **Update downloader** in gui-dlp to install or update yt-dlp. FFmpeg is required for MP3 conversion and merging separate video and audio streams. [SHA-256 checksums](https://github.com/davidebocca2003-boop/yt-dlp-GUI/releases/latest/download/SHA256SUMS)

## Download a video or playlist

Paste a link and click **Analyze**. Choose a format or select the videos you want from the playlist. Click **Download** to start now or add the selection to the queue. Unfinished downloads stay in the queue when you close the app. Entries that use browser cookies stay in the current session.

Choose **Language** and reopen gui-dlp to switch between English and Italian.

## Download from a web player

Paste the page URL in the same box. If yt-dlp cannot read the page directly, gui-dlp opens it in Firefox in the background to find the stream. You can then download it, choose **Audio only**, or add the page to the queue.

The DEB recommends Firefox, Node.js, and the `ws` module for stream detection. If you installed from the ZIP, install Firefox and run `sudo apt install nodejs node-ws`. Browser detection works with public streams without DRM. Subtitles depend on the stream. JSON metadata export is unavailable for streams detected by Firefox.

## Development

Run `xvfb-run -a /usr/bin/python3 -m unittest discover -s tests -v` and `node --test tests/test_stream_capture.js`. The integration tests serve HLS, DASH, and MP4 fixtures locally and check the downloaded files with FFprobe.

Built around [yt-dlp](https://github.com/yt-dlp/yt-dlp). [Codex](https://openai.com/codex/) assisted with the code, tests, and documentation.
