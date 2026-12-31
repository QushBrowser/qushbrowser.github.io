#!/usr/bin/env node
// Generates static localized landing pages from index.html + assets/i18n.js.
// Run after editing index.html or assets/i18n.js: node tools/build-locales.mjs
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const template = fs.readFileSync(path.join(root, "index.html"), "utf8");
const i18nSrc = fs.readFileSync(path.join(root, "assets/i18n.js"), "utf8");

function extractObject(name, nextName) {
  const re = new RegExp(`const ${name} = (\\{[\\s\\S]*?\\n  \\});\\n\\n  const ${nextName}`);
  const match = i18nSrc.match(re);
  if (!match) throw new Error(`Could not extract ${name} from assets/i18n.js`);
  return new Function(`return (${match[1]});`)();
}

const translations = extractObject("translations", "imageSets");
const imageSets = extractObject("imageSets", "ogImages");
const siteBase = "https://qushbrowser.github.io/";
const locales = ["en", "zh-Hans", "zh-Hant", "es", "pt", "pt-BR", "ru", "id"];
const htmlLang = {
  "zh-Hans": "zh-CN", "zh-Hant": "zh-TW", en: "en", es: "es",
  pt: "pt-PT", "pt-BR": "pt-BR", ru: "ru", id: "id"
};
const ogLocale = {
  "zh-Hans": "zh_CN", "zh-Hant": "zh_TW", en: "en_US", es: "es_ES",
  pt: "pt_PT", "pt-BR": "pt_BR", ru: "ru_RU", id: "id_ID"
};

const escapeHtml = (value) => String(value)
  .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
const escapeAttr = (value) => escapeHtml(value).replace(/"/g, "&quot;");
const escapeRegExp = (value) => value.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");

function replaceMeta(html, attr, name, value) {
  const re = new RegExp(`(<meta ${attr}="${escapeRegExp(name)}" content=")[^"]*(">)`);
  return html.replace(re, `$1${escapeAttr(value)}$2`);
}

function buildJsonLd(lang, dict, canonical) {
  const inLanguage = ["zh-CN", "zh-TW", "en", "es", "pt", "pt-BR", "ru", "id"];
  const shot = (name) => siteBase + `assets/screenshots/${lang}/${name}`;
  const graph = [
    {
      "@type": "WebSite",
      "@id": siteBase + "#website",
      "url": canonical,
      "name": "Qush",
      "inLanguage": htmlLang[lang]
    },
    {
      "@type": "Organization",
      "@id": siteBase + "#organization",
      "name": "Qush",
      "url": "https://github.com/QushBrowser",
      "sameAs": ["https://github.com/QushBrowser"],
      "email": "appsservice0214@gmail.com",
      "contactPoint": {
        "@type": "ContactPoint",
        "contactType": "customer support",
        "email": "appsservice0214@gmail.com"
      }
    },
    {
      "@type": "SoftwareApplication",
      "@id": siteBase + "#app",
      "name": "Qush",
      "url": canonical,
      "description": dict["meta.description"],
      "applicationCategory": "UtilitiesApplication",
      "operatingSystem": "Android 8.0+",
      "softwareVersion": "0.2.0",
      "fileSize": "560KB",
      "inLanguage": inLanguage,
      "downloadUrl": siteBase + "download/qush.apk",
      "screenshot": [shot("home.png"), shot("reader.png"), shot("toc.png"), shot("settings.png")],
      "publisher": { "@id": siteBase + "#organization" },
      "offers": { "@type": "Offer", "price": "0", "priceCurrency": "USD" }
    },
    {
      "@type": "FAQPage",
      "@id": canonical + "#faq",
      "mainEntity": [1, 2, 3, 4, 5, 6].map((n) => ({
        "@type": "Question",
        "name": dict[`faq.q${n}`],
        "acceptedAnswer": { "@type": "Answer", "text": dict[`faq.a${n}`] }
      }))
    }
  ];
  return { "@context": "https://schema.org", "@graph": graph };
}

function localize(lang) {
  const dict = translations[lang];
  const images = imageSets[lang];
  if (!dict || !images) throw new Error(`Missing translations or images for ${lang}`);
  const isDefault = lang === "en";
  const canonical = isDefault ? siteBase : siteBase + lang + "/";
  const ogImage = siteBase + (isDefault ? "assets/og-image.png" : `assets/og-image-${lang}.png`);
  const brandHref = isDefault ? "/" : `/${lang}/`;
  let html = template;

  html = html.replace(/<html lang="[^"]*">/, `<html lang="${htmlLang[lang]}">`);
  html = html.replace(/<title>[^<]*<\/title>/, `<title>${escapeHtml(dict["meta.title"])}</title>`);
  html = replaceMeta(html, "name", "description", dict["meta.description"]);
  html = replaceMeta(html, "property", "og:title", dict["meta.ogTitle"]);
  html = replaceMeta(html, "property", "og:description", dict["meta.ogDescription"]);
  html = replaceMeta(html, "property", "og:locale", ogLocale[lang]);
  html = replaceMeta(html, "property", "og:url", canonical);
  html = replaceMeta(html, "property", "og:image", ogImage);
  html = replaceMeta(html, "property", "og:image:alt", dict["meta.ogTitle"]);
  html = replaceMeta(html, "name", "twitter:title", dict["meta.ogTitle"]);
  html = replaceMeta(html, "name", "twitter:description", dict["meta.ogDescription"]);
  html = replaceMeta(html, "name", "twitter:image", ogImage);
  html = replaceMeta(html, "name", "twitter:image:alt", dict["meta.ogTitle"]);
  html = html.replace(/(<link rel="canonical" href=")[^"]*(">)/, `$1${canonical}$2`);

  // JSON-LD: WebSite + Organization + SoftwareApplication + FAQPage
  html = html.replace(/(<script type="application\/ld\+json">)([\s\S]*?)(<\/script>)/, (m, open, body, close) => {
    return open + JSON.stringify(buildJsonLd(lang, dict, canonical), null, 2) + close;
  });

  // Brand link points at the locale home.
  html = html.replace(/<a class="brand" href="\/" aria-label="Qush">/, `<a class="brand" href="${brandHref}" aria-label="Qush">`);

  // Language picker anchors: mark the current language.
  html = html.replace(/ aria-current="true"/g, "");
  html = html.replace(
    new RegExp(`(<a class="lang-option"[^>]*data-lang="${escapeRegExp(lang)}"[^>]*)(>)`),
    '$1 aria-current="true"$2'
  );

  // Localized text nodes and attributes.
  html = html.replace(/<([a-z0-9]+)([^>]*\sdata-i18n="([^"]+)"[^>]*)>([\s\S]*?)<\/\1>/gi, (m, tag, attrs, key, inner) => {
    const value = dict[key];
    return typeof value === "string" ? `<${tag}${attrs}>${escapeHtml(value)}</${tag}>` : m;
  });
  html = html.replace(/<[^>]*\bdata-i18n-alt="([^"]+)"[^>]*>/g, (tag, key) => {
    const value = dict[key];
    return typeof value === "string" ? tag.replace(/\balt="[^"]*"/, `alt="${escapeAttr(value)}"`) : tag;
  });
  html = html.replace(/<[^>]*\bdata-i18n-aria-label="([^"]+)"[^>]*>/g, (tag, key) => {
    const value = dict[key];
    return typeof value === "string" ? tag.replace(/\baria-label="[^"]*"/, `aria-label="${escapeAttr(value)}"`) : tag;
  });

  // Localized screenshot assets (template defaults are English).
  html = html.replace(/\/assets\/screenshots\/en\/home\.png/g, images.home);
  html = html.replace(/\/assets\/screenshots\/en\/home-720\.webp/g, images.home.replace(/\.png$/, "-720.webp"));
  html = html.replace(/\/assets\/screenshots\/en\/toc\.png/g, images.reading);
  html = html.replace(/\/assets\/screenshots\/en\/toc-720\.webp/g, images.reading.replace(/\.png$/, "-720.webp"));

  return html;
}

for (const lang of locales) {
  if (lang === "en") {
    fs.writeFileSync(path.join(root, "index.html"), localize(lang));
    console.log("wrote index.html");
    continue;
  }
  const dir = path.join(root, lang);
  fs.mkdirSync(dir, { recursive: true });
  fs.writeFileSync(path.join(dir, "index.html"), localize(lang));
  console.log(`wrote ${lang}/index.html`);
}
