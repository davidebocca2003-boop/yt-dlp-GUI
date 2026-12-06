# Changelog

## 1.0.0

First published Linux packages under the **gui-dlp** name. The installer and application menu use the new name.

### Interface and localization

- Renamed the application and desktop launcher to **gui-dlp**.
- Added an **English / Italiano** selector. The setting is saved and takes effect when the app reopens.
- Translated the repository documentation, installer and build messages, and the README screenshot into English.
- Opening the launcher again brings the existing window to the front.
- The **Only this video (for playlist links)** checkbox explains when the option applies.

### Queue

- **Queue video** is next to **Download**. Analyzed videos show their titles in the queue, and new items can be added while other downloads are running.
- The queue restores pending and failed links with their settings. Links added with browser cookies remain in the current window.
- **Clear completed** removes finished items from the queue while keeping the files in the download folder.

### Download options and reliability

- Named presets save the mode, quality, format, destination, and download options.
- Playlists can be stored in dedicated folders with sequentially numbered files.
- Select an output format, download subtitles in chosen languages, and save metadata as JSON or embed it in media files.
- Validate links before passing them to yt-dlp and keep playlist folders inside the chosen destination. Common errors include instructions for retrying.

## 1.1.1

- Added a `.deb` package for installation through the package manager.
- Added direct links to the `.deb` and the ZIP installer for user-local installation.
- Both packages include SHA-256 checksums.

## 1.1.0

- **Paste** detects multiple links and opens the queue dialog with those links already entered.
- The queue skips identical pending jobs. The same link can be queued in another format.
- The progress bar shows which link is being processed.
- The window and release title show version **1.1**.

## 0.2.0

- Added a download queue for videos and playlists, with one link per line.
- Queued selections retain their quality, audio or video mode, and checked playlist items.
- Downloads run in order. The queue can be paused and resumed, and failed links can be retried.

## 0.1.0

First Linux release.

- Video and playlist analysis, with thumbnails and item selection.
- Quality selection using yt-dlp, plus an audio-only mode and MP3 conversion when FFmpeg is installed.
- Optional browser cookies and in-app updates for yt-dlp and Deno.
- User-local installer with desktop and application menu launchers.
