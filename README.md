# The Daily Briefing

A clean, white news page for **Formula 1, soccer, the Trump administration and tech**, rebuilt from the outlets' own RSS feeds twice a day.

Everything is in one file, `site/index.html`. The menu switches between Today, F1, Soccer, Trump Admin and Tech without opening new tabs. Headlines and summaries come straight from each outlet's feed, with photos, and a "Today's big stories" section shows how different outlets cover the same story.

No packages to install: it only needs Python 3.9 or newer.

## Folder layout

| Path | What it is |
|---|---|
| `build.py` | Outlet list (`SECTIONS`), feed fetching, photo lookup, grouping shared stories |
| `themes.py` | HTML and CSS for the page |
| `site/index.html` | The finished page (this is what gets hosted) |
| `data/cache.json` | Last good copy of each feed, used when an outlet is down |
| `.github/workflows/daily-briefing.yml` | Rebuilds the page at 6:30 AM and 6:30 PM (Tokyo time) and commits it |
| `netlify.toml` / `wrangler.toml` | Hosting settings for Netlify or Cloudflare Pages |

## Put it on GitHub

1. Create an empty repository on github.com (no README, no .gitignore).
2. In this folder:

   ```bash
   git init -b main
   git add .
   git commit -m "Daily briefing"
   git remote add origin https://github.com/YOUR-NAME/YOUR-REPO.git
   git push -u origin main
   ```

3. On GitHub, open the repository's **Actions** tab, choose **Daily briefing**, and press **Run workflow** once to check it works. After that it runs by itself twice a day.

## Host it (pick one)

- **Netlify:** Add new site → Import from GitHub → pick the repository. `netlify.toml` already sets the publish folder to `site`, with no build command.
- **Cloudflare Pages:** Workers & Pages → Create → Pages → Connect to Git → pick the repository. Build command: *(leave empty)*. Build output directory: `site`.

Both redeploy automatically every time the daily workflow commits a new page.

## Changing the update times

Edit the two `cron` lines in `.github/workflows/daily-briefing.yml`. GitHub uses UTC, so 6:30 AM Tokyo is `30 21 * * *`. The `TZ` line sets the time zone shown on the page.

## Running it on your Mac

```bash
python3 build.py
open site/index.html
```

A launchd job on this Mac (`~/Library/LaunchAgents/com.dailynews.briefing.plist`) also rebuilds the page locally. Once GitHub Actions is doing the daily update, turn the Mac job off so the two don't produce conflicting copies:

```bash
launchctl bootout gui/$(id -u)/com.dailynews.briefing
```

Then get the latest page with `git pull`.

## Adding an outlet

Add `("Name", "rss-url", "homepage-url")` to a section's outlet list in `build.py`.

Keyboard: `H` Today · `1–4` sections · `/` search headlines. Direct links: `index.html#f1`, `#soccer`, `#trump`, `#tech`.
