# The Pro Wrestling Beat

Independent pro wrestling coverage, built on the same publishing system as The Detroit Beat.

## Included
- Automated wrestling news wire with promotion filters and source attribution.
- Original columns, features, interviews and match reports from Markdown.
- A results hub for event recaps and results you enter.
- Audio page for podcast episodes and interviews.
- About, advertise and contact pages.
- Decap CMS starter newsroom at `/admin/`.
- Scheduled GitHub Actions build; static site output goes to `docs/`.

## Publish with GitHub Pages
1. Open **Settings → Pages** in this repository.
2. Under **Build and deployment**, choose **Deploy from a branch** and select `main` / `docs`, or choose **GitHub Actions** if you prefer the included Pages workflow.
3. Run **Actions → Build The Pro Wrestling Beat → Run workflow** to build the first version.
4. The site will be available at `https://thedetroitbeat.github.io/TheProWrestlingBeat/`.

The site is portable: no custom domain is required. Add one later without changing the editorial content.

## Newsroom
The CMS files are included, but the GitHub OAuth connection must be configured before the admin login can work. Do not publish OAuth secrets in this repository. See `admin/config.yml` and configure a trusted OAuth provider first.

## Add an original story
Create a Markdown file in `content/articles/` with front matter:

```yaml
---
title: "Your headline"
slug: "your-headline"
date: "2026-12-25"
promotion: "AEW"
category: "Column"
author: "The Editorial Desk"
excerpt: "A short description."
status: "published"
---
Your story goes here.
```

## Add an audio episode
Put the audio file in `content/audio/episodes/` and add its title, description and relative file path to `content/audio.json`.

## Feed notes
The wire links readers to original publishers; it does not republish full articles. Feeds can change or go offline, so check the Actions log when a source stops updating. The initial source list is a starter set and can be refined as we test it.
