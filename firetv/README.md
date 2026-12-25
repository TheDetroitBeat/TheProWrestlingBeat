# Pro Wrestling Beat TV

A private Android TV / Fire TV companion app. The first build opens Baked Live in a full-screen WebView and supports basic Fire TV remote navigation.

## Build

The APK is built by GitHub Actions; no Android development tools are needed on the iPad.

1. Open the repository's **Actions** tab.
2. Select **Build Pro Wrestling Beat TV**.
3. Choose **Run workflow**.
4. When the run completes, open its **Releases** link and download `ProWrestlingBeat-TV.apk`.

Every successful workflow run publishes a versioned prerelease with the APK attached.

## Current scope

- Full-screen Baked Live web experience.
- JavaScript, browser storage and HTML5 media playback enabled.
- Fire TV / Android TV launcher entry.
- Back button returns through browser history; Menu reloads the page.
- App remains separate from the website in `docs/`.

This is an app shell, not a copy of Baked Live's proprietary source code. Playback and some controls depend on Baked Live's own site compatibility and the Fire TV system WebView. DRM-protected streams and unsupported embedded players may not work.

## Install

Enable **Install Unknown Apps** for the app used to download/open the APK in Fire TV settings. Download the APK from the GitHub Release on the Cube using a compatible downloader/browser, then open it to install. The exact steps can vary by Fire OS version.
