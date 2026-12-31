# Technical design

## Boundaries

```mermaid
flowchart LR
    A[CSV / standalone XLSX] --> I[io.py\nSchema / formula guards]
    B[Editable estimate XLSX] --> I
    I --> D[domain.py\nDecimal & validation]
    D --> W[workbook.py\nExcel formulas + inputs]
    D --> P[pdf.py\nCustomer projection]
    D --> Q[pdf.py\nInternal projection]
    C[cli.py] --> I
    C --> W
    C --> P
    C --> Q
```

`domain` has no IO dependencies. `io` reads values rather than using cached formula results; formulas in raw input fields are rejected, and XLSX compressed/uncompressed size, macros and external links are checked. Text imported into editable cells is forced to string type to prevent formula interpretation. `workbook` creates a standard OOXML artifact via the project's portable openpyxl dependency. `pdf` uses ReportLab tables with repeated headers, explicit customer/internal branches and escaped user text. Public PDF has separate permitted columns, not masked internal columns. It never includes the workbook or internal PDF as an attachment. The user must not deliberately place costing details in fields intended for clients. Output is written locally; no network publishing.

## Data layout

Project carries stable keys incl. language, currency, dates and pricing assumptions. BOQ includes stable ASCII field names and human-readable localised labels. Schedule has name, due date, percentage share. Import produces a new workbook and never overwrites source or an existing target. For output data, Python's Decimal values are canonical; Excel formula totals are independently reconciled in QA. The two sources of calculation must stay in sync; changes to pricing rules require updating formulas and tests.

## Packaging

`uv.lock` pins the environment. ReportLab PDF embeds a subset of DejaVu Sans, including Polish glyphs. The included license describes DejaVu/Bitstream terms; no warranty. Local testing only. No new GitHub workflow. The PDF renderer supports explicit local PNG/JPEG logo input and a hex accent color.

## Risks and mitigations

- Excel formula caches: ignored by Python; use raw values, validate and calculate independently. Excel native reprint requires recalculation; after adding rows/stages prefer Python export.
- Confidentiality: do not send workbook/internal report to third party; no cost fields in public projection, independent filenames and header labels.
- Untrusted file: validate schema, numeric domains, limits, dates, duplicates, ZIP expansion and input formulas. XLSX is data only. Do not use macro-enabled files. Not a complete hostile-document sandbox; treat files from untrusted sources accordingly.
- Money: per-line half-up cent rounding, one tax rate and one currency, final payment absorbs residual. No automated tax advice or FX conversion.
- Layout: customer demo 3 pages, internal 4; long detail tables split across pages, visual smoke test on generated demos.
