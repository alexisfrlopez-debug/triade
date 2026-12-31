#!/usr/bin/env node
/**
 * render_native.js — le moteur de rendu des documents du projet · the project's rendering engine
 *
 *   node scripts/render_native.js --all [--out DIR]       les quatre documents et la compilation · the four documents and the compilation
 *   node scripts/render_native.js --doc dossier|guide|menace|spec|complet [--out DIR]
 *   node scripts/render_native.js --all --check           puis le vérificateur sur le texte rendu de chaque PDF · then the checker on each PDF's rendered text
 *
 * FR — Markdown → HTML par pandoc, HTML → PDF par le navigateur d'impression (Playwright, Chromium) :
 * la pagination est celle du navigateur (sauts de page, veuves et orphelines, en-têtes de tableaux
 * répétés, `break-inside`) ; l'en-tête courant et le folio « N / total » sont posés par les gabarits
 * d'impression ; le sommaire de la compilation lit ses folios sur le corps rendu — extraits du PDF
 * lui-même par pdftotext, passe après passe, jusqu'à ce qu'ils ne bougent plus. Ce que le moteur ne
 * fait pas est dit dans son en-tête : ni boîtes de marge CSS, ni pages nommées, ni remise à zéro des
 * compteurs par section — la page de sommaire porte le folio « 1 », pas « i ». Aucune bibliothèque de
 * pagination tierce. La construction reproductible octet pour octet n'est pas acquise (les polices et
 * le moteur varient) — dit.
 * EN — Markdown → HTML by pandoc, HTML → PDF by the print browser (Playwright, Chromium): pagination is
 * the browser's own (page breaks, widows and orphans, repeated table heads, `break-inside`); the
 * running head and the "N / total" folio are laid by the print templates; the compilation's contents
 * read their folios on the rendered body — extracted from the PDF itself by pdftotext, pass after
 * pass, until they stop moving. What the engine does not do is stated in its header: no CSS margin
 * boxes, no named pages, no per-section counter resets — the contents' page bears folio "1", not "i".
 * No third-party pagination library. The byte-for-byte reproducible build is not acquired (fonts and
 * engine vary) — stated.
 */
const fs = require("fs");
const path = require("path");
const { execFileSync, spawnSync } = require("child_process");
const GLOBAL = require("child_process").execSync("npm root -g").toString().trim();
const { chromium } = require(require("path").join(GLOBAL, "playwright"));
const { PDFDocument, StandardFonts, rgb } = require(require("path").join(GLOBAL, "pdf-lib"));

const ROOT = path.resolve(__dirname, "..");
const NAVY = "#1f3a5f";
const DOCS = {
  dossier: { src: "docs/dossier-de-conception-v1.10.md", out: "ZetaOS-dossier-de-conception-v1.10.pdf", fr: "Dossier de conception", en: "Design Document", version: "v1.10",
    abstract: "Le document de référence du projet ZetaOS — les deux formes (la Couche, l'Image), le cœur TRIADE, le shell Zeta, la sécurité, la feuille de route, les risques, la gouvernance. · The ZetaOS project's reference document — the two forms (the Layer, the Image), the TRIADE core, the Zeta shell, security, the roadmap, the risks, governance." },
  guide: { src: "docs/guide-de-presentation-v1.10.md", out: "ZetaOS-guide-de-presentation-v1.10.pdf", fr: "Guide de présentation", en: "Presentation Guide", version: "v1.10",
    abstract: "Ce qu'est ZetaOS, ce qui est prouvé, ce qui est promis, et comment l'essayer. · What ZetaOS is, what is proven, what is promised, and how to try it." },
  menace: { src: "docs/modele-de-menace-v1.4.md", out: "ZetaOS-modele-de-menace-v1.4.pdf", fr: "Modèle de menace", en: "Threat Model", version: "v1.4",
    abstract: "Huit adversaires, les biens à protéger, les frontières de confiance, les mesures — et ce qui reste exposé. · Eight adversaries, the assets to protect, the trust boundaries, the controls — and what remains exposed." },
  spec: { src: "triade/SPEC-v2.md", out: "ZetaOS-triade-specification-v2.3.0.pdf", fr: "Spécification TRIADE v2", en: "TRIADE Specification v2", version: "v2.3.0",
    abstract: "Le format 2 du cœur TRIADE : journal chaîné, scellé et signé ; hachages à domaine séparé et JSON canonique ; arbre de Merkle et divulgation sélective ; sessions à effacement par destruction de clé ; ancrage à deux tiers. · The TRIADE core's format 2: chained, sealed and signed journal; domain-separated hashes and canonical JSON; Merkle tree and selective disclosure; sessions erased by key destruction; two-tier anchoring." },
};
const COMPLET = { out: "ZetaOS-dossier-complet-v1.2.pdf", version: "v1.2", date: "30 décembre 2026 · December 30, 2026" };
const PARTS = [
  { key: "dossier", fr: "PREMIÈRE PARTIE — LE DOSSIER DE CONCEPTION", en: "PART ONE — THE DESIGN DOCUMENT" },
  { key: "guide", fr: "DEUXIÈME PARTIE — LE GUIDE DE PRÉSENTATION", en: "PART TWO — THE PRESENTATION GUIDE" },
  { key: "menace", fr: "TROISIÈME PARTIE — LE MODÈLE DE MENACE", en: "PART THREE — THE THREAT MODEL" },
  { key: "spec", fr: "QUATRIÈME PARTIE — LA SPÉCIFICATION TRIADE", en: "PART FOUR — THE TRIADE SPECIFICATION" },
];

function pandoc(mdPath, shift) {
  let md = fs.readFileSync(mdPath, "utf8");
  // les marqueurs de ratios et de bloc stats ne sont pas du contenu · ratio and stats markers are not content
  md = md.replace(/<!--stats-->\n?/g, "").replace(/<!--ratios:([\d.,\s]*)-->\n?/g, (m, r) => `<!--ratios:${r}-->\n`);
  if (shift) {
    md = md.replace(/^# [^\n]*\n/, "");   // le titre de la pièce vit dans l'étiquette de partie · the piece's title lives in the part label
    md = md.replace(/^(#{1,5}) /gm, (m, h) => "#" + h + " ");
  }
  const html = execFileSync("pandoc", ["-f", "markdown", "-t", "html5", "--wrap=none", "--tab-stop=2"], { input: md, encoding: "utf8", cwd: path.dirname(mdPath) });
  return postProcess(embedFigures(html, mdPath));
}

// FR — Les figures entrent au PDF en données embarquées. Une page posée par setContent n'a pas d'URL de base : un chemin relatif
// (assets/…) ne s'y résout jamais, et le navigateur dessine son icône d'image absente — ainsi six figures furent-elles cassées dans
// tous les PDF livrés avant la v0.36.0. Une figure introuvable arrête le rendu : elle se nomme, elle ne se remplace pas.
// EN — Figures enter the PDF as embedded data. A page set by setContent has no base URL: a relative path (assets/…) never resolves
// there, and the browser draws its missing-image icon — thus six figures were broken in every PDF delivered before v0.36.0. A figure
// that cannot be found stops the rendering: it is named, not replaced.
const MIME = { ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".gif": "image/gif", ".webp": "image/webp", ".svg": "image/svg+xml" };
function embedFigures(html, mdPath) {
  return html.replace(/(<img\b[^>]*\bsrc=")([^"]+)(")/g, (whole, open, src, close) => {
    if (/^[a-z][a-z0-9+.-]*:/i.test(src)) return whole;   // data:, https:, file: — déjà une URL · already a URL
    const file = path.resolve(path.dirname(mdPath), decodeURIComponent(src));
    const mime = MIME[path.extname(file).toLowerCase()];
    if (!mime || !fs.existsSync(file)) {
      console.error(`figure introuvable · figure not found: ${src} (depuis · from ${path.relative(ROOT, mdPath)})`);
      process.exit(2);
    }
    return `${open}data:${mime};base64,${fs.readFileSync(file).toString("base64")}${close}`;
  });
}

function postProcess(html) {
  // les largeurs de colonnes : ratios → colgroup · column widths: ratios → colgroup
  html = html.replace(/<!--ratios:([\d.,\s]*)-->\s*(<table>[\s\S]*?<\/table>)/g, (m, r, table) => {
    const ratios = r.split(",").map((x) => parseFloat(x)).filter((x) => !isNaN(x));
    if (!ratios.length) return table;
    const cols = ratios.map((x) => `<col style="width:${(x * 100).toFixed(1)}%">`).join("");
    return table.replace("<table>", `<table><colgroup>${cols}</colgroup>`);
  });
  // les légendes de tableaux · table legends
  html = html.replace(/<p><em>(Tableau \d+ —[\s\S]*?)<\/em><\/p>/g, '<p class="legend">$1</p>');
  html = html.replace(/<p><em>(Table \d+ —[\s\S]*?)<\/em><\/p>/g, '<p class="legend">$1</p>');
  // les identifiants de titres, pour le sommaire · heading ids, for the contents
  let n = 0;
  html = html.replace(/<h([1-4])((?: [a-z-]+="[^"]*")*)?>([\s\S]*?)<\/h\1>/g, (m, lvl, attrs, text) => {
    const id = / id="([^"]*)"/.exec(attrs || "");
    const hid = (id && id[1]) || ("h" + (++n));
    const cls = / class="([^"]*)"/.exec(attrs || "");
    return `<h${lvl} id="${hid}"${cls ? ` class="${cls[1]}"` : ""}>${text}</h${lvl}>`;
  });
  return html;
}

function stripTags(s) { return s.replace(/<[^>]+>/g, "").replace(/&amp;/g, "&").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&nbsp;/g, " ").trim(); }

function tocEntries(html, minLevel, maxLevel) {
  const out = [];
  const re = /<h([1-4])[^>]*?id="([^"]*)"[^>]*>([\s\S]*?)<\/h\1>/g;
  let m;
  while ((m = re.exec(html))) {
    const lvl = +m[1];
    if (lvl < minLevel || lvl > maxLevel) continue;
    out.push({ lvl, id: m[2], text: stripTags(m[3].replace(/<br\s*\/?>/g, " · ")) });
  }
  return out;
}

const CSS = `
@page { size: A4; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { font-family: "Liberation Serif", "DejaVu Serif", serif; font-size: 10.5pt; line-height: 1.42; color: #1a1a1a; margin: 0; }
h1, h2, h3, h4, h5 { font-family: "Liberation Sans", "DejaVu Sans", sans-serif; color: ${NAVY}; break-after: avoid; page-break-after: avoid; line-height: 1.25; }
h1 { font-size: 19pt; margin: 0 0 10pt 0; }
h2 { font-size: 14.5pt; margin: 18pt 0 7pt 0; }
h3 { font-size: 12pt; margin: 14pt 0 5pt 0; }
h4 { font-size: 10.5pt; margin: 12pt 0 4pt 0; }
h1.part { font-size: 15pt; letter-spacing: 0.4pt; margin: 0 0 6pt 0; padding-top: 6pt; border-top: 2px solid ${NAVY}; break-before: page; page-break-before: always; }
h2.partlang { font-size: 9.5pt; letter-spacing: 1pt; text-transform: uppercase; font-weight: normal; color: #555; margin: 0 0 14pt 0; }
p { margin: 0 0 7pt 0; text-align: justify; orphans: 3; widows: 3; }
p.legend { font-size: 8.8pt; font-style: italic; color: #555; text-align: left; margin: 4pt 0 12pt 0; }
ul, ol { margin: 0 0 8pt 0; padding-left: 18pt; }
li { margin: 0 0 4pt 0; }
table { font-family: "Liberation Sans", "DejaVu Sans", sans-serif; font-size: 8.3pt; line-height: 1.3; border-collapse: collapse; width: 100%; margin: 6pt 0 4pt 0; }
thead { display: table-header-group; }
tr { break-inside: avoid; page-break-inside: avoid; }
th, td { border: 0.6pt solid #9aa7b6; padding: 3pt 4pt; vertical-align: top; text-align: left; }
th { background: #e8edf3; font-weight: bold; }
td[style*="text-align: right"], th[style*="text-align: right"] { text-align: right; }
code { font-family: "Liberation Mono", "DejaVu Sans Mono", monospace; font-size: 8.6pt; background: #f1f3f6; padding: 0 2pt; border-radius: 2pt; }
pre { font-family: "Liberation Mono", "DejaVu Sans Mono", monospace; font-size: 7.8pt; line-height: 1.3; background: #f6f7f9; border-left: 2pt solid #c3ccd8; padding: 6pt 8pt; margin: 6pt 0 10pt 0; white-space: pre-wrap; break-inside: avoid; }
pre code { background: none; padding: 0; }
img { max-width: 100%; height: auto; }
blockquote { margin: 8pt 0; padding: 4pt 10pt; border-left: 2pt solid #c3ccd8; color: #333; }
a { color: ${NAVY}; text-decoration: none; }
hr { border: 0; border-top: 0.6pt solid #c3ccd8; margin: 14pt 0; }
strong { color: #111; }
/* le sommaire · the contents */
.toc { break-after: page; page-break-after: always; }
.toc h1 { font-size: 15pt; }
.toc .e { display: flex; font-family: "Liberation Sans", sans-serif; font-size: 9pt; line-height: 1.55; margin: 0; }
.toc .e .t { flex: 1; padding-right: 4pt; }
.toc .e .f { flex: 0 0 12mm; text-align: right; color: #444; }
.toc .e.lvl1 { font-weight: bold; text-transform: uppercase; font-size: 9.5pt; margin-top: 7pt; }
.toc .e.lvl2 { text-transform: uppercase; font-weight: normal; color: #555; letter-spacing: 0.8pt; margin-top: 4pt; }
.toc .e.lvl3 { padding-left: 6mm; }
.toc .e.lvl4 { padding-left: 12mm; font-size: 8.6pt; }
`;

// L'en-tête courant et le folio se posent APRÈS la fusion (pdf-lib) : la couverture n'en porte pas,
// et le corps est numéroté à partir d'elle — le sommaire lit ses folios sur le document final.
// The running head and the folio are laid AFTER the merge (pdf-lib): the cover carries none, and
// the body is numbered from it — the contents read their folios on the final document.
async function renderPdf(browser, html, margins) {
  const page = await browser.newPage();
  await page.setContent(html, { waitUntil: "load" });
  const buf = await page.pdf({ format: "A4", printBackground: true, displayHeaderFooter: false, margin: margins, preferCSSPageSize: false });
  await page.close();
  return buf;
}

async function assemble(coverBuf, bodyBuf, title) {
  const out = await PDFDocument.create();
  const font = await out.embedFont(StandardFonts.Helvetica);
  const coverDoc = await PDFDocument.load(coverBuf);
  const [cover] = await out.copyPages(coverDoc, [0]);
  out.addPage(cover);
  const body = await PDFDocument.load(bodyBuf);
  const pages = await out.copyPages(body, body.getPageIndices());
  pages.forEach((p) => out.addPage(p));
  const total = out.getPageCount();
  const grey = rgb(0.47, 0.47, 0.47);
  const running = `ZetaOS — ${title}`;
  for (let i = 1; i < total; i++) {
    const pg = out.getPage(i);
    const { width, height } = pg.getSize();
    const left = 20 * 72 / 25.4;
    pg.drawText(running.length > 110 ? running.slice(0, 108) + "…" : running, { x: left, y: height - 14 * 72 / 25.4, size: 7.5, font, color: grey });
    pg.drawText("ZetaOS", { x: width - left - font.widthOfTextAtSize("ZetaOS", 7.5), y: height - 14 * 72 / 25.4, size: 7.5, font, color: grey });
    const folio = `${i + 1} / ${total}`;
    pg.drawText(folio, { x: (width - font.widthOfTextAtSize(folio, 7.5)) / 2, y: 11 * 72 / 25.4, size: 7.5, font, color: grey });
  }
  // les dates du document naissent de SOURCE_DATE_EPOCH quand il est posé : deux rendus d'une même source, octet pour octet ·
  // the document's dates are born from SOURCE_DATE_EPOCH when set: two renders of one source, byte for byte
  if (process.env.SOURCE_DATE_EPOCH) {
    const fixed = new Date(Number(process.env.SOURCE_DATE_EPOCH) * 1000);
    out.setCreationDate(fixed);
    out.setModificationDate(fixed);
  }
  return Buffer.from(await out.save());
}

function coverHtml(doc) {
  return `<!doctype html><html><head><meta charset="utf-8"><style>
@page { size: A4; margin: 0; }
html, body { margin: 0; padding: 0; }
body { font-family: "Liberation Sans", "DejaVu Sans", sans-serif; color: #1a1a1a; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.band { background: ${NAVY}; color: #fff; padding: 30mm 20mm 18mm 20mm; height: 30mm; box-sizing: content-box; }
.brand { font-size: 28pt; font-weight: bold; margin-bottom: 16mm; }
.formula { font-size: 8pt; color: #c9d6e6; }
.title { color: ${NAVY}; margin: 24mm 20mm 0 20mm; }
.title .fr { font-size: 21pt; font-weight: bold; }
.title .en { font-size: 16pt; }
.meta { margin: 30mm 20mm 0 20mm; font-size: 10.5pt; }
.meta .v { font-weight: bold; }
.meta .rule { width: 36mm; border-top: 2.5pt solid ${NAVY}; margin: 6mm 0; }
.abstract { font-family: "Liberation Serif", "DejaVu Serif", serif; font-size: 8.5pt; line-height: 1.45; color: #444; text-align: left; max-width: 150mm; }
.foot { position: absolute; bottom: 12mm; left: 20mm; font-size: 7.5pt; color: #777; }
</style></head><body><div class="band"><div class="brand">ZetaOS</div><div class="formula">Linux + Zeta en shell + Wine + cœur TRIADE · Linux + Zeta as the shell + Wine + the TRIADE core</div></div>
<div class="title"><div class="fr">${doc.fr}</div><div class="en">${doc.en}</div></div>
<div class="meta"><div class="v">Version ${doc.version}</div><div>${doc.date || COMPLET.date}</div><div class="rule"></div>
<div class="abstract">${doc.abstract}</div></div>
<div class="foot">Projet ZetaOS · Dépôt alexisfrlopez-debug/zetaos · Dossier Drive /ZetaOS</div></body></html>`;
}

function tocHtml(entries, folios) {
  return `<section class="toc"><h1>Sommaire · Contents</h1>` + entries.map((e, i) =>
    `<div class="e lvl${e.lvl}"><span class="t">${e.text}</span><span class="f">${folios ? (folios[i] || "") : ""}</span></div>`).join("") + `</section>`;
}

async function renderPage(browser, html, outPath, title) {
  const page = await browser.newPage();
  await page.setContent(html, { waitUntil: "load" });
  await page.pdf({ path: outPath, format: "A4", printBackground: true, displayHeaderFooter: true,
    margin: { top: "22mm", bottom: "20mm", left: "20mm", right: "20mm" }, headerTemplate: headerTemplate(title), footerTemplate: FOOTER,
    preferCSSPageSize: false });
  await page.close();
}

function pageTexts(pdf) {
  const n = parseInt(execFileSync("pdfinfo", [pdf]).toString().match(/Pages:\s+(\d+)/)[1], 10);
  const pages = [];
  for (let i = 1; i <= n; i++) pages.push(execFileSync("pdftotext", ["-f", String(i), "-l", String(i), "-layout", pdf, "-"]).toString());
  return pages;
}

function findFolios(pages, entries, tocPages) {
  const norm = (s) => s.replace(/\s+/g, " ").trim();   // sensible à la casse : le corps porte la casse de la source · case-sensitive: the body carries the source's case
  const folios = [];
  // la recherche est MONOTONE : chaque folio vaut au moins le précédent — une étiquette de partie (« VERSION FRANÇAISE »,
  // « ENGLISH VERSION ») revient à chaque pièce, et la recherche d'antan, reprenant au début, renvoyait la première
  // venue · the search is MONOTONIC: each folio is at least the previous one — a part label ("VERSION FRANÇAISE",
  // "ENGLISH VERSION") recurs in every piece, and the former search, starting over, returned the first it met
  let from = tocPages;
  for (const e of entries) {
    const needle = norm(e.text.split(" · ")[0]).slice(0, 48);   // une étiquette de partie tient sur deux lignes · a part label spans two lines
    let found = "";
    for (let i = from; i < pages.length; i++) {
      if (norm(pages[i]).includes(needle)) { found = String(i + 1); from = i; break; }
    }
    if (!found) {   // rien après le précédent : on chercherait avant lui, ce qui est faux · nothing after the previous one: searching before it would be wrong
      console.error("sommaire : folio introuvable après la page · contents: folio not found after page", from + 1, "—", needle);
    }
    folios.push(found);
  }
  return folios;
}

async function main() {
  const args = process.argv.slice(2);
  const out = path.resolve(ROOT, args.includes("--out") ? args[args.indexOf("--out") + 1] : "build/pdf");
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch();
  const margins = { top: "22mm", bottom: "20mm", left: "20mm", right: "20mm" };
  const which = args.includes("--doc") ? [args[args.indexOf("--doc") + 1]] : Object.keys(DOCS).concat(["complet"]);

  for (const key of which) {
    const complet = key === "complet";
    const doc = complet ? { fr: "Le dossier complet", en: "The Complete Document", version: COMPLET.version, date: COMPLET.date,
      abstract: "Dossier bilingue — première partie en français, seconde en anglais ; en cas de divergence, la version française prévaut. · Bilingual document — first part in French, second in English; should the two versions diverge, the French version prevails." } : DOCS[key];
    if (!doc) { console.error("unknown doc", key); process.exit(2); }
    // la compilation : quatre pièces, titres décalés d'un niveau · the compilation: four pieces, headings shifted one level
    const body = complet
      ? PARTS.map((p) => `<h1 class="part" id="part-${p.key}">${p.fr}<br>${p.en}</h1>` + pandoc(path.join(ROOT, DOCS[p.key].src), true)).join("\n")
      : pandoc(path.join(ROOT, doc.src), false).replace(/^\s*<h1 id="[^"]*">[\s\S]*?<\/h1>/, "");   // le titre de tête vit sur la couverture · the head title lives on the cover
    const entries = tocEntries(body, 1, complet ? 4 : 3);
    const title = complet ? `Le dossier complet · The Complete Document — ${COMPLET.version}` : `${doc.fr} · ${doc.en} — ${doc.version}`;
    const coverBuf = await renderPdf(browser, coverHtml(doc), { top: "0", bottom: "0", left: "0", right: "0" });
    let folios = null, tocPages = 1, final = null;
    for (let pass = 0; pass < 4; pass++) {
      const html = `<!doctype html><html><head><meta charset="utf-8"><style>${CSS}</style></head><body>${tocHtml(entries, folios)}${body}</body></html>`;
      final = await assemble(coverBuf, await renderPdf(browser, html, margins), title);
      const outPath = path.join(out, complet ? COMPLET.out : doc.out);
      fs.writeFileSync(outPath, final);
      const pages = pageTexts(outPath);
      // les pages de sommaire : celles qui portent une part des entrées (la couverture les précède) · the contents' pages: those carrying a share of the entries (the cover precedes them)
      const norm = (x) => x.replace(/\s+/g, " ").toUpperCase();
      let newToc = 1;
      for (let i = 1; i < pages.length; i++) {
        const hits = entries.filter((e) => norm(pages[i]).includes(norm(e.text).slice(0, 40))).length;
        if (hits >= 2) newToc = i + 1; else break;   // continues, jamais au-delà d'une page sans entrées · contiguous, never past a page without entries
      }
      const newFolios = findFolios(pages, entries, newToc);
      const stable = folios && newFolios.join(",") === folios.join(",");
      folios = newFolios; tocPages = newToc;
      if (stable) break;
    }
    console.log(`${complet ? COMPLET.out : doc.out}: ${pageTexts(path.join(out, complet ? COMPLET.out : doc.out)).length} pages, ${entries.length} entries in the contents, ${folios.filter(Boolean).length} folios read`);
  }
  await browser.close();

  if (args.includes("--check")) {
    const pdfs = fs.readdirSync(out).filter((f) => f.endsWith(".pdf")).map((f) => path.join(out, f));
    const r = spawnSync("python3", ["-I", path.join(ROOT, "tools", "verif-coherence-docs.py"), "--report", path.join(ROOT, "docs", "rapport-coherence-docs.json"), ...pdfs.flatMap((p) => ["--text", p])], { stdio: "inherit" });
    process.exit(r.status);
  }
}

main().catch((e) => { console.error(e); process.exit(1); });
