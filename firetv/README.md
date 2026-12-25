# Pro Wrestling Beat TV

A private Android TV / Fire TV app for personal use. The app is separate from the public website in `docs/`.

## Current app

- Native Pro Wrestling Beat TV home screen (no Baked Live branding or chat).
- Designed for a Fire TV remote and landscape television display.
- Add and remove personal video sources; the list is saved on the Fire TV.
- Full-screen Media3 video player with remote playback controls.
- Supports direct HTTP/HTTPS HLS (`.m3u8`), DASH (`.mpd`) and MP4 stream URLs, subject to the stream's access rules and codec support.

## Important source limitation

Add a direct media-stream URL, not a normal webpage URL. A webpage containing an embedded player is not the same as a direct video stream. DRM-protected services, login-gated streams, unsupported codecs, and providers that block playback in third-party apps may not work. Only add streams you are authorized to access.

## Build

GitHub Actions builds the APK; no Android development tools are needed on the iPad.

1. Open the repository's **Actions** tab.
2. Select **Build Pro Wrestling Beat TV**.
3. Choose **Run workflow**.
4. When the run completes, open its **Releases** link and download `ProWrestlingBeat-TV.apk`.

Every successful workflow run publishes a versioned prerelease with the APK attached.

## Install

The APK can be downloaded on the Fire TV Cube using Downloader. Enable **Install Unknown Apps** for Downloader in Fire TV settings, then download and open the APK from the GitHub Release.
