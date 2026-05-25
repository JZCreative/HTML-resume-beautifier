# Export Workflow

## Preferred

1. Generate the self-contained HTML with `scripts/build_resume_html.py`.
2. Before delivery, make the export runtime self-contained:
   - Download `html2canvas` once.
   - Embed the browser-side script into the HTML instead of leaving it as a CDN dependency.
   - Keep headshots and other local images embedded as data URIs when the file will be opened from `file://`.
3. Open the HTML in a browser.
4. Use the built-in toolbar:
   - `Export PNG`: creates a 2480 x 3508 A4 image.
   - `Export PDF`: wraps the same rendered canvas into one A4 PDF page.
5. Inspect the result visually.

## Why HTML First

The HTML is the design source of truth. Avoid separately redrawing the resume in a PDF library unless browser or canvas export is blocked, because duplicated layout logic can drift from the visible design.

## Hard Reminder

- A local HTML resume is not export-ready if it still depends on remote `html2canvas` loading.
- If `html2canvas` is not embedded, the user must be warned explicitly that `file://` export can fail, toolbar buttons can appear broken, and PDF export can hit tainted-canvas errors.

## Visual QA Checklist

- The page is a single A4 page.
- No content overlaps.
- The bottom content has visible breathing room.
- The headshot is visible and not distorted.
- Export controls do not appear in exported image/PDF.
- No design credits or internal notes appear unless the user asked for them.
- Text is legible at 100% zoom.

## Fallbacks

- If embedded `html2canvas` is unavailable or broken, repair that first rather than silently trusting a weaker export path.
- Only use a `foreignObject` canvas fallback when you have verified that the browser still allows clean export from that canvas.
- If browser export is still blocked, export a high-resolution PNG screenshot of the page and wrap it into a PDF as a last resort.
