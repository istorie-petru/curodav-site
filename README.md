# Curodav site

The one-page site for Curodav, built by `build.py` (Python 3 standard library only) and published with GitHub Pages.

```bash
python3 build.py dist
```

The Releases section is generated from the GitHub Releases of `istorie-petru/curodav` (web app) and `istorie-petru/curodav-sdk` (Android apps, one release holding the four APKs). `data/releases.json` is the last successful fetch, used when GitHub cannot be reached. The deploy workflow runs daily, so a new release shows up without editing the site. For private repositories add a `RELEASES_TOKEN` secret (read access to releases).

The page loads nothing from other sites and runs no scripts.
