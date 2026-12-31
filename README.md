# Qush website

Static GitHub Pages site for Qush. No build step, external fonts, scripts, or CDNs.

## Files

- `index.html` — English landing page (`/`).
- `zh-Hans/`, `zh-Hant/`, `es/`, `pt/`, `pt-BR/`, `ru/`, `id/` — generated static locale pages; regenerate with `node tools/build-locales.mjs` after editing `index.html` or `assets/i18n.js`.
- `privacy.html` — English-only privacy policy for Google Play (`noindex`, not linked from the landing page).
- `assets/i18n.js` — 8-language copy, localized image sets, and language picker.
- `assets/site.css` — landing-page styles.
- `assets/screenshots/<locale>/` — localized home, reader, contents, and settings PNGs plus `-720.webp` companions.
- `assets/og-image*.png` — localized 1200×630 social share cards; regenerate with `python3 tools/build-og-images.py`.
- `tools/` — locale-page and OG-image generators (not part of the public page content).
- `assets/qr-download.png` — QR code for the direct APK URL.
- `robots.txt`, `sitemap.xml` — crawler files; sitemap lists all 8 locale URLs with hreflang alternates.
- `llms.txt` — concise English summary and key facts for AI answer engines.

## Before publishing

1. Replace the placeholder links in `index.html`:
   - APK: `https://qushbrowser.github.io/download/qush.apk`
   - Google Play: `https://play.google.com/store/apps/details?id=com.qush.browser`
2. Rerun `node tools/build-locales.mjs` to regenerate the localized pages. If the APK URL changes, regenerate `assets/qr-download.png` and update JSON-LD `downloadUrl`, `softwareVersion`, and `fileSize`.
3. Deploy via `.github/workflows/pages.yml` (Settings → Pages → GitHub Actions). URLs assume the repo is `qushbrowser.github.io`; the privacy policy URL is `https://qushbrowser.github.io/privacy.html`.
4. Keep `privacy.html` in sync with the app's actual data practices.

## Local preview

```bash
python3 -m http.server 8000
```

Open <http://localhost:8000/>.

## Notes

- When replacing a screenshot, regenerate its 720px WebP companion with the same `-720.webp` suffix.
- Language URLs are path-based (`/es/`, `/zh-Hans/`, etc.); legacy `?lang=` links redirect to the matching path. Each locale page has static metadata, canonical/hreflang links, localized OG image, FAQ, and JSON-LD (`WebSite`, `Organization`, `SoftwareApplication`, `FAQPage`).
