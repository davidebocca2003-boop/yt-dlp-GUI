# Changelog

## 1.1.0

- Paste a public web player link into gui-dlp. If yt-dlp cannot read the page directly, gui-dlp opens it in Firefox in the background to find the stream. The same link works for analysis, direct downloads, and the queue.
- Browser-detected streams support format selection and audio-only downloads. Firefox, Node.js, and the `ws` module are required for stream detection.
- The Linux ZIP and DEB both include stream detection. This feature supports public streams without DRM. Subtitles depend on the stream, and JSON metadata export is unavailable for links resolved by Firefox.

## 1.0.0

First published build named **gui-dlp**, with the same name in the desktop launcher and application menu.

- **Download queue.** Paste several links at once or queue an analyzed video or playlist selection. Analyzed items retain their title, quality, and download options. Add links while downloads are running, retry failures, or clear completed entries.
- **Queue recovery.** Pending and failed entries are restored when the app reopens. Links added with browser cookies remain available for the current session.
- **Formats and presets.** Save frequently used settings, choose the output format, download subtitles in selected languages, and save metadata as JSON or embed it in the media. Playlists can be saved in separate folders with numbered filenames.
- **English and Italian.** Choose the interface language in the app. The selection takes effect when the app reopens.
- **Linux packages.** The release includes a `.deb` and a user-local ZIP installer, with SHA-256 checksums for both.

## 0.1.0

First Linux release.

- Video and playlist analysis, with thumbnails and item selection.
- Quality selection using yt-dlp, plus an audio-only mode and MP3 conversion when FFmpeg is installed.
- Optional browser cookies and in-app updates for yt-dlp and Deno.
- User-local installer with desktop and application menu launchers.
