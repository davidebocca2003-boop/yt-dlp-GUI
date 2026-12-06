# Changelog

## 1.0.0

First release under the **gui-dlp** name. The Linux installer, desktop shortcut, and application menu use the new name.

- **Download queue.** Paste several links at once or queue an analyzed video or playlist selection. Entries retain their title, quality, and options. Add links while downloads are running, retry failures, or clear completed entries.
- **Queue recovery.** Pending and failed entries are restored when the app reopens. Links added with browser cookies remain available for the current session.
- **Formats and presets.** Save frequently used settings, choose the output format, download subtitles in selected languages, and save metadata as JSON or embed it in the media. Playlists can be saved in separate folders with numbered filenames.
- **English and Italian.** The language selector takes effect when the app reopens. The playlist checkbox clarifies how to download only the linked video.
- **Linux packages.** The release includes a `.deb` and a user-local ZIP installer, with SHA-256 checksums for both.

## 0.1.0

First Linux release.

- Video and playlist analysis, with thumbnails and item selection.
- Quality selection using yt-dlp, plus an audio-only mode and MP3 conversion when FFmpeg is installed.
- Optional browser cookies and in-app updates for yt-dlp and Deno.
- User-local installer with desktop and application menu launchers.
