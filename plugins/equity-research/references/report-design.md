# Research report design system

Shared tokens live in scripts/report_theme.py. Use navy headings, teal/slate data series, restrained red for downside, white backgrounds, visible currency, units, as-of dates and source IDs. Never communicate meaning by color alone. Use accessible labels and repeat table headers. Keep the executive-first order and the exact recommendation/disclaimer checks unchanged. Formatting must not change any published financial values or approval status. NO_RATING is a neutral publication state, not a sell signal.

Word and PDF use the same editorial hierarchy; Excel retains numeric cells and formulas; PowerPoint prioritizes readable evidence; HTML remains self-contained. Use platform fonts or open licensed equivalents without embedding proprietary fonts. All changes require artifact extraction, regression tests and human layout inspection.

Word/PDF: A4 editorial format, issuer/date line, shared heading hierarchy, repeated table headers and page numbers. Executive summary remains first analytical section; no cover recommendation preceding it. PDF text extraction and Word paragraph order must pass existing guards; visually inspect multi-page tables and long source URLs.

Excel DCF What-if is an exploratory copy of base scenario inputs with formula-linked discount schedule and EV/equity/fair value. It does not revise the approved report or rating. Blue inputs are editable; invalid WACC/growth or shares are blocked by formula checks. This is not a complete three-statement forecast; external recalculation and visual inspection are required.

PowerPoint uses a 16:9 research presentation, navy title hierarchy, restrained accent rule, numbered footer and alternating evidence table rows. Preserve the exact Research Conclusion heading and research-only notice for extraction. Layout must still be inspected with long claims and table values.

HTML uses responsive layout, internal navigation, native collapsible supporting research, scrollable numeric tables and embedded charts. No CDN, external JS or remote tracking. The research-only conclusion remains in the narrative; one dedicated final disclosure follows sources. Detailed research defaults open; this is not a live market dashboard or editable HTML model.

## Institutional theme v1
The bundled `templates/institutional/` directory holds the HTML template, CSS and layout targets. Matplotlib charts use shared tokens, 300 dpi PNG output and compact currency scales; Word/PDF use dark table headers, subtle row bands and numerical alignment. Charts appear beside their relevant analytical sections. The layout targets are advisory, not a reason to suppress required content. Theme and template hashes are recorded in the audit. The automated QA receipt checks PNG integrity, PDF page geometry and extractable text, slide shape geometry, and existing export content guards; visual inspection, plot value checks and independent spreadsheet recalculation remain required. The HTML template is autoescaped and uses local embedded resources only.

## Reader PDF composition (incremental v3)
The market navigation points to the actual market snapshot. Move the full exhibit index to the reference pages so long figure lists do not crowd out opening findings. Use a compact exhibit-specific heading, readable source caption and bounded image height; preserve figure bookmarks and research-only conclusion. This is an incremental layout change, not visual acceptance of the full v3 template.

## Concise narrative
Reader layouts deduplicate exact repeated claims within a section while preserving all distinct evidence references, claim types and qualifications. Do not paraphrase away material limitations or deduplicate across independent analytical sections. The canonical snapshot/model remains unchanged. Keep the main findings concise; detailed calculations remain in supporting outputs.

## Chart-first report v3 features
Python creates the exhibits from a single validated snapshot. Use mplfinance for recent observed-session candles and Matplotlib for other static exhibits. Keep historical price, adjustment basis, observation window and source limitations visible. Chart provenance uses a digest-bound manifest and actual plotted source selection. PDF and HTML report-quality records compare selected assets with embedded PNG counts; native HTML price interaction is local and script-free. Excel includes native linked charts. See the sample generator and report-v3-synthetic fixture for reproducible acceptance. Chart counts are evidence-dependent, not mandatory quotas. The proposed 85/100 editorial score requires independent review; no automatic pass is issued.

The recent 21-session and 126-session daily charts and up to 104 observed weekly bars use supplied sessions only; weekly aggregation does not establish exchange-session completeness. Benchmark comparison requires at least 20 exact common dates and comparable currency/adjustment basis. The benchmark series are rebased to 100 and missing observations are not filled.

## Design qualification (M15)
Run `python scripts/design_qualification.py --directory /path/to/rendered-report --out /new/review-directory` after generating PDF and HTML. It checks the existing audit, reopens both artifacts, rasterizes every PDF page, and writes a hash-bound review packet. Inspect every image at readable scale and the actual HTML at desktop/mobile widths. The checklist covers executive brevity, relevant exhibits, missing-data filler, labels, collisions, pagination and explicit limitations. Do not approve a synthetic sample as live company research. DOCX/PPTX visual rendering and spreadsheet recalculation remain separately reviewed.

## Snapshot-bound report inspection (M16)
`python scripts/report_inspection.py --input research.json --directory /path/to/report --out /new/inspection.json` independently reopens the audited export set and reconciles the exact snapshot, valuation calculations, financial CSV rows, source-bound chart inventory, selected reader exhibits and embedded HTML image bytes. It does not claim to infer plotted values from pixels, detect every clipping/overlap or verify external source truth. Use the design review packet and independent source/calculation review for those checks.

## Independent report score (M17)
Use `python scripts/report_scoring.py --input research.json --directory /path/to/report --out /new/review.json` to prepare a review after full five-format inspection. An independent human reviewer enters integer 0–5 scores (0 absent/incorrect, 1 poor, 2 insufficient, 3 adequate, 4 strong, 5 excellent) with concrete evidence for every dimension. Score weights: accuracy/evidence 30%, completeness 20%, analytical usefulness 20%, visualization 15%, readability 10%, reproducibility 5%. Run the same command with `--review /path/to/completed-review.json` and a new output path. Score >=85 and every critical check passed are required. Missing evidence, self-review, synthetic artifacts and critical failures block qualification even at a high score. This is an editorial assessment, not a stock rating or a regulatory certification.
