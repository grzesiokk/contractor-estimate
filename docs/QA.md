# Local verification

- Python 3.12, frozen uv dependency resolution; initial setup succeeded.
- pytest: 20 passed (reference accounting, invalid values, duplicate IDs, stage sum, rounding, zero sales, language/currency workbook roundtrip, CSV and XLSX import equivalence, source preservation, spreadsheet formula inputs rejected, customer versus internal PDF separation, long table pagination, literal formula-looking strings).
- Independent spreadsheet engine: initial Pricing values 21,570.00 cost, 26,962.50 before discount, 24,266.25 net, 4,853.25 tax, 29,119.50 gross, 2,696.25 profit, 11.1111% margin. Changed first quantity from 1 to 2, gross changed to 30,537.00, then restored. Python and initial workbook agree.
- PL/EN PDFs rendered using Poppler; public 3 pages, internal 4 pages in both languages; Polish glyphs and page hierarchy visually reviewed. 80-line test proves all IDs survive pagination. Separate public PDF checks check absence of internal labels and presence of every item.
- Limitations: Microsoft Excel desktop and its print engine unavailable; no guarantee of exact native Excel print pagination. Independent engine and OOXML structural inspection only. Native output when number of stages changes requires adjusting stage/print area; full output uses Python. Manual desktop smoke test recommended before public release.
- No GitHub Actions used. Synthetic inputs only; no secrets or real client records. Public examples contain synthetic inputs only; no source-code license is declared at present.
