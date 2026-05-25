#!/usr/bin/env python3
"""Build a self-contained A4 resume HTML from neutral resume JSON."""

from __future__ import annotations

import argparse
import base64
import html
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
THEMES = json.loads((ROOT / "assets" / "themes.json").read_text(encoding="utf-8"))


def esc(value) -> str:
    return html.escape(str(value or ""), quote=True)


def data_uri(path: str | None, base_dir: Path | None = None) -> str | None:
    if not path:
        return None
    p = Path(path).expanduser()
    if not p.is_absolute() and base_dir is not None:
        p = (base_dir / p).resolve()
    if not p.exists():
        return None
    mime = "image/png" if p.suffix.lower() == ".png" else "image/jpeg"
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode("ascii")


def theme_css(theme_name: str) -> str:
    theme = THEMES.get(theme_name) or THEMES["claude"]
    lines = [":root {"]
    for key, value in theme.items():
        css_key = key.replace("_", "-")
        lines.append(f"  --{css_key}: {value};")
    lines.append("}")
    return "\n".join(lines)


def theme_selector_options(selected_theme: str) -> str:
    options = []
    for name in sorted(THEMES):
        selected = ' selected="selected"' if name == selected_theme else ""
        options.append(f'<option value="{esc(name)}"{selected}>{esc(name)}</option>')
    return "".join(options)


def render_contacts(contacts) -> str:
    rows = []
    for item in contacts or []:
        rows.append(
            f'<div class="contact-row"><strong>{esc(item.get("label"))}</strong>'
            f'<span>{esc(item.get("value"))}</span></div>'
        )
    return "\n".join(rows)


def render_sidebar(sidebar) -> str:
    parts = []
    for section in sidebar or []:
        items = []
        for item in section.get("items", []):
            label = item.get("label")
            text = item.get("text", item if isinstance(item, str) else "")
            if label:
                items.append(f"<li><strong>{esc(label)}</strong> {esc(text)}</li>")
            else:
                items.append(f"<li>{esc(text)}</li>")
        parts.append(
            f'<section class="side-section"><h2 class="side-title">{esc(section.get("title"))}</h2>'
            f'<ul class="side-list">{"".join(items)}</ul></section>'
        )
    return "\n".join(parts)


def render_highlights(highlights) -> str:
    return "\n".join(
        f'<div class="highlight"><strong>{esc(h.get("title"))}</strong><span>{esc(h.get("text"))}</span></div>'
        for h in highlights or []
    )


def render_sections(sections) -> str:
    rendered = []
    for section in sections or []:
        title = esc(section.get("title"))
        layout = section.get("layout", "timeline")
        if layout == "bullets":
            items = "".join(f'<li>{esc(item.get("text", item))}</li>' for item in section.get("items", []))
            body = f'<ul class="compact-list">{items}</ul>'
        else:
            items = []
            for item in section.get("items", []):
                date = esc(item.get("date"))
                text = item.get("text") or item.get("title") or ""
                if item.get("title") and item.get("text"):
                    text = f'{item.get("title")}：{item.get("text")}'
                items.append(f'<li><span class="date">{date}</span><span class="body">{esc(text)}</span></li>')
            body = f'<ol class="timeline">{"".join(items)}</ol>'
        rendered.append(f'<section class="section"><h2 class="section-title">{title}</h2>{body}</section>')
    return "\n".join(rendered)


def build(data: dict, base_dir: Path | None = None) -> str:
    meta = data.get("meta", {})
    basics = data.get("basics", {})
    theme_name = meta.get("theme", "claude")
    metric = basics.get("metric", {})
    photo = data_uri((data.get("photo") or {}).get("path"), base_dir=base_dir)
    photo_alt = esc((data.get("photo") or {}).get("alt", "Headshot"))
    theme_options = theme_selector_options(theme_name)
    themes_payload = json.dumps(THEMES, ensure_ascii=False)
    portrait = (
        f'<figure class="portrait-card"><img src="{photo}" alt="{photo_alt}"></figure>'
        if photo else '<div class="monogram">CV</div>'
    )
    return f"""<!doctype html>
<html lang="{esc(meta.get("language", "en"))}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(basics.get("name", "Resume"))}</title>
<style>
{theme_css(theme_name)}
* {{ box-sizing: border-box; }}
body {{ margin: 0; min-height: 100vh; display: grid; place-items: start center; padding: 20px; background: var(--canvas); color: var(--ink); font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Arial, sans-serif; }}
@page {{ size: A4; margin: 0; }}
@media print {{ body {{ padding: 0; background: var(--paper); }} .export-toolbar {{ display: none !important; }} .page {{ box-shadow: none; }} }}
.page {{ width: 210mm; height: 297mm; overflow: hidden; background: linear-gradient(90deg, var(--panel) 0 31.6%, transparent 31.6%), var(--paper); box-shadow: 0 18px 50px rgba(0,0,0,.18); }}
.resume {{ display: grid; grid-template-columns: 66mm 1fr; height: 100%; }}
aside {{ color: var(--panel-text); padding: 14mm 7.5mm 12mm 9.5mm; }}
main {{ padding: 14mm 12mm 12mm 11mm; }}
.portrait-card, .monogram {{ width: 46mm; height: 58mm; margin: 0 0 9mm; border: 1px solid rgba(255,255,255,.14); overflow: hidden; background: var(--panel-soft); display: grid; place-items: center; color: var(--accent); font-size: 24pt; font-weight: 800; }}
.portrait-card img {{ width: 100%; height: 100%; object-fit: cover; object-position: 50% 18%; display: block; }}
.side-section {{ border-top: 1px solid rgba(255,255,255,.14); padding-top: 4mm; margin-top: 5mm; }}
.side-title, .section-title {{ display: flex; align-items: center; gap: 2.6mm; margin: 0 0 3mm; color: var(--accent); font-size: 8pt; font-weight: 800; }}
.side-title::before, .section-title::before {{ content: ""; width: 5mm; height: 1.2mm; background: var(--accent); }}
.contact-row {{ display: grid; gap: .8mm; margin-bottom: 3mm; font-size: 7.2pt; line-height: 1.3; color: var(--panel-muted); }}
.contact-row strong, .side-list strong {{ color: var(--panel-text); }}
.side-list, .compact-list {{ list-style: none; padding: 0; margin: 0; display: grid; gap: 1.8mm; font-size: 7.35pt; line-height: 1.35; }}
.side-list li, .compact-list li {{ position: relative; padding-left: 3mm; }}
.side-list li::before, .compact-list li::before {{ content: ""; position: absolute; left: 0; top: 1.7mm; width: 1.1mm; height: 1.1mm; background: var(--accent); }}
.name-block {{ display: grid; grid-template-columns: minmax(0, 1fr) 38mm; gap: 8mm; padding-bottom: 5mm; border-bottom: 1px solid var(--line); }}
h1 {{ margin: 0; font-size: 34pt; line-height: .95; letter-spacing: 0; }}
.roman {{ display: block; margin-top: 2mm; color: var(--accent-deep); font: 700 11pt Georgia, serif; }}
.positioning {{ margin: 4mm 0 0; color: var(--muted); font-size: 8.8pt; line-height: 1.5; }}
.summary-card {{ padding: 4mm; border: 1px solid var(--line); background: rgba(255,255,255,.5); }}
.summary-card span {{ display: block; color: var(--quiet); font-size: 6.8pt; font-weight: 800; }}
.summary-card strong {{ display: block; margin: 1mm 0; color: var(--accent-deep); font: 800 20pt Georgia, serif; }}
.summary-card p {{ margin: 0; color: var(--muted); font-size: 7pt; line-height: 1.3; }}
.highlights {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 3.2mm; margin: 5mm 0; }}
.highlight {{ border-top: 2px solid var(--accent); padding-top: 2.5mm; }}
.highlight strong {{ display: block; font-size: 8pt; }}
.highlight span {{ display: block; color: var(--muted); font-size: 6.8pt; line-height: 1.3; }}
.section {{ margin-top: 4.5mm; }}
.timeline {{ list-style: none; padding: 0; margin: 0; display: grid; gap: 2mm; }}
.timeline li {{ display: grid; grid-template-columns: 23mm 1fr; gap: 3.2mm; padding-bottom: 1.8mm; border-bottom: 1px solid color-mix(in srgb, var(--line), transparent 40%); font-size: 7.45pt; line-height: 1.35; }}
.date {{ color: var(--accent-deep); font-weight: 800; font-size: 7pt; }}
.body {{ color: var(--ink); }}
.export-toolbar {{ position: fixed; top: 14px; right: 14px; z-index: 9999; display: flex; align-items: center; gap: 8px; padding: 8px; background: rgba(47,41,37,.88); }}
.export-toolbar label {{ color: #fff7ee; font-size: 12px; font-weight: 600; }}
.export-toolbar select, .export-toolbar button {{ border: 0; height: 32px; padding: 0 12px; cursor: pointer; }}
.export-toolbar select {{ min-width: 160px; background: #fff7ee; color: #2f2925; }}
.export-status {{ min-width: 110px; color: #fff7ee; font-size: 12px; }}
</style>
</head>
<body>
<div class="export-toolbar" data-html2canvas-ignore="true">
  <label for="theme-picker">Theme</label>
  <select id="theme-picker" onchange="applyTheme(this.value)">{theme_options}</select>
  <button id="export-png-btn" type="button">Export PNG</button>
  <button id="export-pdf-btn" type="button">Export PDF</button>
  <button id="print-btn" type="button">Print</button>
  <span class="export-status" id="export-status" aria-live="polite"></span>
</div>
<article class="page"><div class="resume"><aside>{portrait}<section class="side-section"><h2 class="side-title">Contact</h2>{render_contacts(basics.get("contacts"))}</section>{render_sidebar(data.get("sidebar"))}</aside><main><header class="name-block"><div><h1>{esc(basics.get("name"))}<span class="roman">{esc(basics.get("latin_name"))}</span></h1><p class="positioning">{esc(basics.get("summary") or basics.get("headline"))}</p></div><div class="summary-card"><span>{esc(metric.get("label"))}</span><strong>{esc(metric.get("value"))}</strong><p>{esc(metric.get("description"))}</p></div></header><section class="highlights">{render_highlights(data.get("highlights"))}</section>{render_sections(data.get("sections"))}</main></div></article>
<script>
const THEMES = {themes_payload};
const EXPORT_WIDTH = 2480;
const EXPORT_HEIGHT = 3508;
const A4_WIDTH_PT = 595.28;
const A4_HEIGHT_PT = 841.89;
const HTML2CANVAS_URLS = [
  "https://html2canvas.hertzen.com/dist/html2canvas.min.js",
  "https://cdn.jsdelivr.net/npm/html2canvas@1.4.1/dist/html2canvas.min.js",
  "https://unpkg.com/html2canvas@1.4.1/dist/html2canvas.min.js"
];
const $ = (selector) => document.querySelector(selector);

function applyTheme(name) {{
  const theme = THEMES[name] || THEMES["claude"];
  for (const [key, value] of Object.entries(theme)) {{
    document.documentElement.style.setProperty(`--${{key.replace(/_/g, "-")}}`, value);
  }}
  const picker = document.getElementById("theme-picker");
  if (picker && picker.value !== name) {{
    picker.value = name;
  }}
}}

function setStatus(message, kind = "info") {{
  const node = document.getElementById("export-status");
  if (node) {{
    node.textContent = message || "";
    node.dataset.kind = kind;
    node.style.display = "block";
  }}
}}

function setBusy(isBusy) {{
  for (const id of ["theme-picker", "export-png-btn", "export-pdf-btn", "print-btn"]) {{
    const node = document.getElementById(id);
    if (node) {{
      node.disabled = isBusy;
      if ("style" in node) {{
        node.style.opacity = isBusy ? "0.62" : "";
        node.style.cursor = isBusy ? "progress" : "";
      }}
    }}
  }}
}}

function downloadBlob(blob, filename) {{
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}}

function asciiBytes(text) {{
  return new TextEncoder().encode(text);
}}

function concatBytes(parts) {{
  const total = parts.reduce((sum, part) => sum + part.length, 0);
  const output = new Uint8Array(total);
  let offset = 0;
  for (const part of parts) {{
    output.set(part, offset);
    offset += part.length;
  }}
  return output;
}}

function dataUrlToBytes(dataUrl) {{
  const binary = atob(dataUrl.split(",")[1] || "");
  const bytes = new Uint8Array(binary.length);
  for (let i = 0; i < binary.length; i += 1) {{
    bytes[i] = binary.charCodeAt(i);
  }}
  return bytes;
}}

function buildPdfFromJpeg(jpegBytes, width, height) {{
  const header = new Uint8Array([37, 80, 68, 70, 45, 49, 46, 51, 10, 37, 255, 255, 255, 255, 10]);
  const content = asciiBytes(`q\n${{A4_WIDTH_PT}} 0 0 ${{A4_HEIGHT_PT}} 0 0 cm\n/Im0 Do\nQ\n`);
  const objects = [
    null,
    asciiBytes(`1 0 obj
<< /Type /Catalog /Pages 2 0 R >>
endobj
`),
    asciiBytes(`2 0 obj
<< /Type /Pages /Kids [3 0 R] /Count 1 >>
endobj
`),
    asciiBytes(`3 0 obj
<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595.28 841.89] /Resources << /XObject << /Im0 4 0 R >> >> /Contents 5 0 R >>
endobj
`),
    concatBytes([
      asciiBytes(`4 0 obj\n<< /Type /XObject /Subtype /Image /Width ${{width}} /Height ${{height}} /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length ${{jpegBytes.length}} >>\nstream\n`),
      jpegBytes,
      asciiBytes(`
endstream
endobj
`),
    ]),
    concatBytes([
      asciiBytes(`5 0 obj\n<< /Length ${{content.length}} >>\nstream\n`),
      content,
      asciiBytes(`endstream
endobj
`),
    ]),
  ];

  const parts = [header];
  const offsets = [0];
  let offset = header.length;
  for (let i = 1; i < objects.length; i += 1) {{
    offsets[i] = offset;
    parts.push(objects[i]);
    offset += objects[i].length;
  }}

  const xrefOffset = offset;
  let xref = `xref
0 6
0000000000 65535 f 
`;
  for (let i = 1; i < objects.length; i += 1) {{
    xref += `${{String(offsets[i]).padStart(10, "0")}} 00000 n 
`;
  }}
  const trailer = `trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n${{xrefOffset}}\n%%EOF`;
  return new Blob([...parts, asciiBytes(xref + trailer)], {{ type: "application/pdf" }});
}}

function loadImage(src) {{
  return new Promise((resolve, reject) => {{
    const img = new Image();
    img.onload = () => resolve(img);
    img.onerror = () => reject(new Error("Unable to load rendered image."));
    img.src = src;
  }});
}}

function parsePositionToken(token, fallback) {{
  const value = String(token || "").trim().toLowerCase();
  if (!value) {{
    return fallback;
  }}
  if (value.endsWith("%")) {{
    const percent = Number.parseFloat(value);
    return Number.isFinite(percent) ? Math.min(1, Math.max(0, percent / 100)) : fallback;
  }}
  if (value === "left" || value === "top") {{
    return 0;
  }}
  if (value === "right" || value === "bottom") {{
    return 1;
  }}
  if (value === "center") {{
    return 0.5;
  }}
  return fallback;
}}

function parseObjectPosition(value) {{
  const parts = String(value || "50% 50%").trim().split(/\s+/);
  if (parts.length === 1) {{
    const single = parsePositionToken(parts[0], 0.5);
    return [single, single];
  }}
  return [
    parsePositionToken(parts[0], 0.5),
    parsePositionToken(parts[1], 0.5),
  ];
}}

function loadScript(src) {{
  return new Promise((resolve, reject) => {{
    const existing = Array.from(document.scripts).find((script) => script.src === src);
    if (existing) {{
      existing.addEventListener("load", resolve, {{ once: true }});
      existing.addEventListener("error", () => reject(new Error(`Failed to load ${{src}}`)), {{ once: true }});
      return;
    }}
    const script = document.createElement("script");
    script.src = src;
    script.async = true;
    script.onload = resolve;
    script.onerror = () => reject(new Error(`Failed to load ${{src}}`));
    document.head.appendChild(script);
  }});
}}

async function ensureHtml2Canvas() {{
  if (window.html2canvas) return window.html2canvas;
  let lastError;
  for (const src of HTML2CANVAS_URLS) {{
    try {{
      setStatus("Loading html2canvas...");
      await loadScript(src);
      if (window.html2canvas) return window.html2canvas;
    }} catch (error) {{
      lastError = error;
    }}
  }}
  throw lastError || new Error("html2canvas failed to load.");
}}

async function waitForAssets() {{
  if (document.fonts && document.fonts.ready) await document.fonts.ready;
  const images = Array.from(document.images);
  await Promise.all(images.map((img) => img.complete ? Promise.resolve() : new Promise((resolve) => {{
    img.onload = resolve;
    img.onerror = resolve;
  }})));
  await Promise.all(images.map((img) => img.decode ? img.decode().catch(() => {{}}) : Promise.resolve()));
}}

async function bakeCoverImages() {{
  await waitForAssets();
  const {{ page, rect: pageRect }} = pageMetrics();
  const exportScale = EXPORT_WIDTH / pageRect.width;
  const restorers = [];
  const images = Array.from(page.querySelectorAll(".portrait-card img"));

  for (const img of images) {{
    const card = img.closest(".portrait-card");
    const cardRect = card ? card.getBoundingClientRect() : img.getBoundingClientRect();
    if (!cardRect.width || !cardRect.height || !img.naturalWidth || !img.naturalHeight) continue;

    const oldSrc = img.getAttribute("src");
    const oldStyle = img.getAttribute("style");
    const computed = window.getComputedStyle(img);
    const [positionX, positionY] = parseObjectPosition(computed.objectPosition);
    const canvas = document.createElement("canvas");
    canvas.width = Math.max(1, Math.round(cardRect.width * exportScale));
    canvas.height = Math.max(1, Math.round(cardRect.height * exportScale));

    const coverScale = Math.max(
      cardRect.width / img.naturalWidth,
      cardRect.height / img.naturalHeight
    );
    const drawnWidth = img.naturalWidth * coverScale;
    const drawnHeight = img.naturalHeight * coverScale;
    const drawX = (cardRect.width - drawnWidth) * positionX;
    const drawY = (cardRect.height - drawnHeight) * positionY;

    try {{
      const ctx = canvas.getContext("2d");
      ctx.drawImage(
        img,
        drawX * exportScale,
        drawY * exportScale,
        drawnWidth * exportScale,
        drawnHeight * exportScale
      );
      img.src = canvas.toDataURL("image/png");
      img.style.width = "100%";
      img.style.height = "100%";
      img.style.objectFit = "fill";
      img.style.objectPosition = "center center";
      restorers.push(() => {{
        if (oldSrc === null) img.removeAttribute("src");
        else img.setAttribute("src", oldSrc);
        if (oldStyle === null) img.removeAttribute("style");
        else img.setAttribute("style", oldStyle);
      }});
    }} catch (_error) {{
      // Keep export moving if portrait baking fails.
    }}
  }}

  return () => {{
    restorers.reverse().forEach((restore) => restore());
  }};
}}

function pageMetrics() {{
  const page = $(".page");
  if (!page) {{
    throw new Error("Resume page not found.");
  }}
  const rect = page.getBoundingClientRect();
  return {{ page, rect }};
}}

function resizeToA4(rawCanvas) {{
  const finalCanvas = document.createElement("canvas");
  finalCanvas.width = EXPORT_WIDTH;
  finalCanvas.height = EXPORT_HEIGHT;
  const ctx = finalCanvas.getContext("2d");
  ctx.fillStyle = "#fbf6ef";
  ctx.fillRect(0, 0, EXPORT_WIDTH, EXPORT_HEIGHT);
  ctx.drawImage(rawCanvas, 0, 0, EXPORT_WIDTH, EXPORT_HEIGHT);
  return finalCanvas;
}}

async function renderWithHtml2Canvas() {{
  const html2canvas = await ensureHtml2Canvas();
  await waitForAssets();
  const {{ page, rect }} = pageMetrics();
  setStatus("Rendering current HTML...");
  const rawCanvas = await html2canvas(page, {{
    backgroundColor: null,
    scale: EXPORT_WIDTH / rect.width,
    useCORS: true,
    allowTaint: true,
    logging: false,
    imageTimeout: 15000,
    scrollX: 0,
    scrollY: 0,
    windowWidth: Math.ceil(document.documentElement.scrollWidth),
    windowHeight: Math.ceil(document.documentElement.scrollHeight),
    ignoreElements: (element) => element.hasAttribute && element.hasAttribute("data-html2canvas-ignore")
  }});
  return resizeToA4(rawCanvas);
}}

function xmlEscape(text) {{
  return text.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}}

function loadCanvasImage(src) {{
  return new Promise((resolve, reject) => {{
    const image = new Image();
    image.onload = () => resolve(image);
    image.onerror = () => reject(new Error("Unable to load rendered image."));
    image.src = src;
  }});
}}

function collectPortraitLayers(page, pageRect) {{
  const scale = EXPORT_WIDTH / pageRect.width;
  return Array.from(page.querySelectorAll(".portrait-card img")).map((img) => {{
    const card = img.closest(".portrait-card") || img;
    const rect = card.getBoundingClientRect();
    const computed = window.getComputedStyle(img);
    return {{
      src: img.currentSrc || img.src,
      x: (rect.left - pageRect.left) * scale,
      y: (rect.top - pageRect.top) * scale,
      width: rect.width * scale,
      height: rect.height * scale,
      naturalWidth: img.naturalWidth || 1,
      naturalHeight: img.naturalHeight || 1,
      objectFit: computed.objectFit || "cover",
      objectPosition: computed.objectPosition || "50% 50%"
    }};
  }}).filter((layer) => layer.src && layer.width > 0 && layer.height > 0);
}}

function drawPortraitLayer(ctx, image, layer) {{
  if (layer.objectFit === "fill") {{
    ctx.drawImage(image, layer.x, layer.y, layer.width, layer.height);
    return;
  }}
  const naturalWidth = image.naturalWidth || layer.naturalWidth;
  const naturalHeight = image.naturalHeight || layer.naturalHeight;
  const scale = layer.objectFit === "contain"
    ? Math.min(layer.width / naturalWidth, layer.height / naturalHeight)
    : Math.max(layer.width / naturalWidth, layer.height / naturalHeight);
  const drawnWidth = naturalWidth * scale;
  const drawnHeight = naturalHeight * scale;
  const [positionX, positionY] = parseObjectPosition(layer.objectPosition);
  const drawX = layer.x + (layer.width - drawnWidth) * positionX;
  const drawY = layer.y + (layer.height - drawnHeight) * positionY;
  ctx.save();
  ctx.beginPath();
  ctx.rect(layer.x, layer.y, layer.width, layer.height);
  ctx.clip();
  ctx.drawImage(image, drawX, drawY, drawnWidth, drawnHeight);
  ctx.restore();
}}

async function drawPortraitLayers(ctx, layers) {{
  for (const layer of layers) {{
    try {{
      const image = await loadCanvasImage(layer.src);
      drawPortraitLayer(ctx, image, layer);
    }} catch (_error) {{
      // Keep export moving even if a portrait cannot be redrawn.
    }}
  }}
}}

async function renderWithForeignObject() {{
  await waitForAssets();
  const {{ page, rect }} = pageMetrics();
  const portraitLayers = collectPortraitLayers(page, rect);
  setStatus("html2canvas unavailable, using offline fallback...");
  const pageClone = page.cloneNode(true);
  pageClone.querySelectorAll(".portrait-card img").forEach((img) => img.remove());
  const styles = Array.from(document.querySelectorAll("style"))
    .map((node) => node.textContent || "")
    .join("\\n");
  pageClone.style.boxShadow = "none";
  pageClone.style.margin = "0";
  pageClone.style.width = rect.width + "px";
  pageClone.style.height = rect.height + "px";
  pageClone.style.transform = "none";
  pageClone.querySelectorAll("[data-html2canvas-ignore]").forEach((node) => node.remove());
  const html = '<div xmlns="http://www.w3.org/1999/xhtml"><style>' + xmlEscape(styles) + '</style>' + pageClone.outerHTML + '</div>';
  const svg = '<svg xmlns="http://www.w3.org/2000/svg" width="' + EXPORT_WIDTH + '" height="' + EXPORT_HEIGHT + '" viewBox="0 0 ' + rect.width + ' ' + rect.height + '"><foreignObject width="100%" height="100%">' + html + '</foreignObject></svg>';
  const blob = new Blob([svg], {{ type: "image/svg+xml;charset=utf-8" }});
  const url = URL.createObjectURL(blob);
  try {{
    const image = new Image();
    image.decoding = "sync";
    image.src = url;
    await new Promise((resolve, reject) => {{
      image.onload = resolve;
      image.onerror = () => reject(new Error("Fallback SVG render failed."));
    }});
    const canvas = document.createElement("canvas");
    canvas.width = EXPORT_WIDTH;
    canvas.height = EXPORT_HEIGHT;
    const ctx = canvas.getContext("2d");
    ctx.fillStyle = "#fbf6ef";
    ctx.fillRect(0, 0, EXPORT_WIDTH, EXPORT_HEIGHT);
    ctx.drawImage(image, 0, 0, EXPORT_WIDTH, EXPORT_HEIGHT);
    await drawPortraitLayers(ctx, portraitLayers);
    return canvas;
  }} finally {{
    URL.revokeObjectURL(url);
  }}
}}

async function renderResumeCanvas() {{
  setStatus("Preparing headshot ratio...");
  const restoreImages = await bakeCoverImages();
  try {{
    try {{
      return await renderWithHtml2Canvas();
    }} catch (error) {{
      console.warn("html2canvas failed, falling back to foreignObject renderer:", error);
      return await renderWithForeignObject();
    }}
  }} finally {{
    restoreImages();
  }}
}}

async function exportPng() {{
  setBusy(true);
  try {{
    setStatus("Starting PNG export...");
    const canvas = await renderResumeCanvas();
    const blob = await new Promise((resolve, reject) => {{
      canvas.toBlob((value) => value ? resolve(value) : reject(new Error("Failed to encode PNG.")), "image/png");
    }});
    downloadBlob(blob, "resume.png");
    setStatus("PNG ready.");
  }} catch (error) {{
    setStatus(`PNG failed: ${{error.message}}`);
    throw error;
  }} finally {{
    setBusy(false);
  }}
}}

async function exportPdf() {{
  setBusy(true);
  try {{
    setStatus("Starting PDF export...");
    const canvas = await renderResumeCanvas();
    const jpegBytes = dataUrlToBytes(canvas.toDataURL("image/jpeg", 0.95));
    const pdf = buildPdfFromJpeg(jpegBytes, canvas.width, canvas.height);
    downloadBlob(pdf, "resume.pdf");
    setStatus("PDF ready.");
  }} catch (error) {{
    setStatus(`PDF failed: ${{error.message}}`);
    throw error;
  }} finally {{
    setBusy(false);
  }}
}}

const exportPngBtn = document.getElementById("export-png-btn");
if (exportPngBtn) {{
  exportPngBtn.addEventListener("click", () => {{
    exportPng().catch(() => undefined);
  }});
}}
const exportPdfBtn = document.getElementById("export-pdf-btn");
if (exportPdfBtn) {{
  exportPdfBtn.addEventListener("click", () => {{
    exportPdf().catch(() => undefined);
  }});
}}
document.getElementById("print-btn")?.addEventListener("click", () => {{
  window.print();
  }});

applyTheme("{esc(theme_name)}");
</script>
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--theme", default=None)
    args = parser.parse_args()
    data = json.loads(args.input.read_text(encoding="utf-8"))
    if args.theme:
        data.setdefault("meta", {})["theme"] = args.theme
    args.out.write_text(build(data, base_dir=args.input.parent), encoding="utf-8")
    print(args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
