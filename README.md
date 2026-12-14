# TENSPACE website (staging)

Static SEO/AEO/GEO homepage in 17 languages. Published with GitHub Pages from the main branch root.

- Hand-written: `index.html` (English, also the template), `es/`, `fr/`, `pt-br/`.
- Generated: `zh-cn/ zh-tw/ ja/ ko/ th/ vi/ id/ ms/ hi/ fil/ de/ ar/ ru/`. Do not edit these by hand.

After changing `index.html` or a translation, rebuild (needs `pip install beautifulsoup4`):

```
python -I build/i18n.py
```

The build also refreshes the language menu, the hreflang links, `sitemap.xml` and the page list in `llms.txt`. Translations are in `build/i18n/<code>.json` as `{English string: translation}`; a string with no translation stays in English and the build lists it. The hand-written es, fr and pt-br pages do not follow changes to the English page.

The 13 added languages are machine translations (2026-12-14) that no native speaker has reviewed yet.
