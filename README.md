# Alifon Innovations

A responsive five-page website for Alifon Innovations, Kopargaon. The design uses deep plum (#4B1E4B), champagne gold (#D4AF7F), warm white (#FAF9F6), bundled typefaces, an illustrated globe.

## Pages

- `index.html` — services, about, process, FAQ and contact
- `services/web-app-development.html`
- `services/tax-accounting.html`
- `services/social-media-management.html`
- `services/digital-marketing.html`
The old Maktab Manager and Tuition Manager URLs redirect to the homepage.

## Run and edit

The generated website is plain HTML, CSS and JavaScript. No package installation, backend, API keys or build step is needed to serve it.

```sh
python3 -m http.server 8000 --bind 0.0.0.0
```

Run from the repository root. Edit shared content in `tools/content.py`, markup in `templates/` and `tools/build_site.py`, and styling/behaviour in `assets/styles.css` and `assets/script.js`. After editing templates or content, regenerate the committed HTML:

```sh
python3 tools/build_site.py
```

The contact form validates input and prepares an encoded WhatsApp message for **8460193580**. The visitor reviews and sends it in WhatsApp. This website does not store submissions or send email.

## Downloadable copy

`downloads/Alifon-Innovations.html` is a standalone copy containing all five pages, fonts and graphics. Open it in a modern browser with JavaScript enabled. Its navigation uses an embedded frame and hash routes. The source website also has ordinary, directly addressable HTML pages.

Regenerate the standalone copy and source ZIP with:

```sh
python3 tools/export_website.py
```

The default output directory is `dist/`; pass another directory as the first argument if needed. After regeneration, copy the standalone HTML to `downloads/` to update the committed download. The ZIP excludes generated downloads, Git metadata and caches.

## Validation

The smoke test uses Node.js, Playwright and Chromium (test tooling only). In the prepared cloud environment:

```sh
node tools/smoke_test.cjs
```

Override `CHROMIUM_PATH` or `TEST_BASE_URL` if necessary. Tests cover all five pages at 12 widths from 320 to 1920 pixels, same-page anchor targets, mobile navigation, redirects for the old product links, contact validation and WhatsApp message encoding. `window.open` is intercepted; tests never send a message. This is browser viewport testing, not certification on every physical device.

For another development machine, install Playwright in an external test workspace and make it available to Node, or install it locally without committing `node_modules`. Use an installed Chromium via `CHROMIUM_PATH`.

## Assets and publishing

Manrope and DM Sans variable Latin fonts are bundled from `@fontsource-variable/manrope@5.3.0` and `@fontsource-variable/dm-sans@5.3.0`; their SIL Open Font Licenses are in `assets/fonts/`. SVG artwork and interface previews are local, so rendering does not depend on external font/image services.

Serve the repository root on any static host. Keep the `assets/`, `services/` and `products/` directories beside `index.html`. A GitHub commit/push saves the source; it does not itself enable GitHub Pages or deploy a public site.

## Original design backup

`backups/Sumair-green-backup.zip` preserves the complete original green website before the plum/gold recolour. Extract it into a separate folder to restore or compare the old design.
