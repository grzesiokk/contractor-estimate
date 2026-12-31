# Contractor Estimate Generator

**Turn a bill of quantities into a professional quotation and a private profitability report.**

A local, spreadsheet-first application for small contractors and project estimators. Edit an Excel workbook or import a structured bill of quantities (BOQ), calculate prices and payment milestones, then generate two separate PDF documents: one for the customer and one for the business.

![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white) ![uv](https://img.shields.io/badge/dependencies-uv-6A4C93) ![Excel](https://img.shields.io/badge/input-Excel%20%2F%20CSV-217346) ![PDF](https://img.shields.io/badge/output-PDF-B30B00) ![Local](https://img.shields.io/badge/runtime-local-174D58)

[Try the Excel example](examples/en/estimate.xlsx) · [Customer PDF](examples/en/proposal_DEMO-HOTEL-001_en.pdf) · [Internal PDF](examples/en/internal_DEMO-HOTEL-001_en.pdf) · [Polish PDF](examples/pl/proposal_DEMO-HOTEL-001_pl.pdf)

![Example customer quotation pages](docs/pdf-preview.png)

## Why this project exists

An estimator often prepares prices in Excel, copies totals into a customer document, and calculates profitability in another spreadsheet. Each change can create inconsistent documents or expose internal costs accidentally. This project demonstrates how to automate that workflow while keeping Excel familiar and the customer-facing document separate from private financial information.

The portfolio scenario is a fictional boutique hotel renovation. All names, prices, quantities and terms are synthetic; this is an independent product demonstration, not commissioned client work.

## What it does

| Capability | Practical value |
|---|---|
| Editable Excel template | Work with highlighted input cells, formulas and a printable proposal sheet. |
| CSV/XLSX BOQ import | Reuse structured quantities and unit costs instead of retyping them. |
| Pricing and profitability | Calculate material, labour and other costs, markup, discount, tax and margin. |
| Payment schedule | Allocate gross sales across milestones and reconcile rounding differences. |
| Two distinct PDF exports | Give the customer a quotation; keep costs and profit in a separate report. |
| PL/EN and USD/EUR/PLN | Localised headings and currency formatting for one currency per estimate. |
| Branding and pagination | Set an accent colour, add an optional logo, and generate multi-page reports. |
| Local validation | Reject invalid values, duplicate items and inconsistent milestone shares before export. |

## From input to deliverable

```mermaid
flowchart LR
    A[Excel estimate] --> C[Validate & calculate]
    B[CSV / XLSX BOQ] --> A
    C --> D[Customer quotation PDF]
    C --> E[Internal profitability PDF]
    C --> F[Excel pricing and schedule]
```

The workbook is the editable project record. Python reads the raw inputs and calculates the outputs independently of Excel's cached formula results. The customer PDF contains an explicit customer-facing selection of fields, rather than merely hiding internal columns.

### Example: boutique hotel renovation

12 cost items, 3 payment milestones, synthetic USD values.

| Financial result | USD |
|---|---:|
| Direct costs | 21,570.00 |
| Price before discount | 26,962.50 |
| Net quotation | 24,266.25 |
| Tax | 4,853.25 |
| **Gross quotation** | **29,119.50** |
| Profit | 2,696.25 |
| Margin | 11.11% |

| Customer receives | Contractor retains |
|---|---|
| [Quotation PDF, 3 pages](examples/en/proposal_DEMO-HOTEL-001_en.pdf) | [Internal report, 4 pages](examples/en/internal_DEMO-HOTEL-001_en.pdf) |
| Scope, sales prices, schedule, terms | Unit costs, pricing assumptions, profit, reconciliation |

![Excel pricing and profitability worksheet](docs/pricing-preview.png)

## Quick start

### Option 1 — explore without installing anything

Download the [English Excel example](examples/en/estimate.xlsx) or [Polish Excel example](examples/pl/estimate.xlsx) using GitHub's download button. Open the workbook in a compatible spreadsheet application, edit the blue input cells on **Project**, **BOQ** and **Schedule**, and save. Pricing totals update through spreadsheet formulas. Explore the sample PDFs above to see the full output format.

### Option 2 — generate and customise your own quotation

Requires Python 3.11+ and [uv](https://docs.astral.sh/uv/). Dependencies are downloaded during initial setup. The generator itself needs no API keys, paid service, macros or online account.

```bash
git clone https://github.com/grzesiokk/contractor-estimate.git
cd contractor-estimate
uv sync --locked
uv run contractor-estimate demo --lang EN --currency USD --out output/en
```

Open `output/en/estimate.xlsx` and edit the project metadata, quantities, costs and commercial terms. Save your changes, then run:

```bash
uv run contractor-estimate validate output/en/estimate.xlsx
uv run contractor-estimate render output/en/estimate.xlsx --out output/revised
```

The `output/revised/` directory contains the regenerated customer quotation and internal profitability report. For a Polish example:

```bash
uv run contractor-estimate demo --lang PL --currency PLN --out output/pl
```

Optional branding: set `brand_color` on the Project sheet and append `--logo path/to/logo.png` when rendering (PNG/JPEG, maximum 2 MB / 4 megapixels).

**For real work, send only the customer PDF.** The workbook and internal report contain detailed costs and must remain private. User-entered text in customer-facing fields should be checked before sending.

## Workbook guide

| Sheet | Purpose |
|---|---|
| Project | Project metadata, language, currency, pricing rates, scope, exclusions, terms and brand accent. |
| BOQ | Item ID, category, description, unit, quantity and unit costs. |
| Pricing | Cost, net/gross sales, taxes and margin; category breakdown. |
| Schedule | Named milestones, due dates and payment percentages. |
| Proposal | Customer-facing sales prices and project terms. |
| Internal | Private costing and reconciliation summary. |

Input rows: BOQ 6–505, columns A–H; calculated columns I–M. Stable technical BOQ headers are in hidden row 4, localised display headers in row 5. Schedule rows 6–35; shares must total 100%. Update the editable Pricing category list when adding categories manually; Python reports derive it dynamically.

For native spreadsheet PDF printing, select only the Proposal sheet. Changing the number of items or milestones may require adjusting the native print area and stage block. The Python PDF path handles full-report pagination automatically and is recommended.

## Import an existing bill of quantities

Use a UTF-8 comma-delimited CSV with dot decimals, or a standalone XLSX with the following headers in row 1 (BOQ sheet or first sheet). The demo includes both formats.

```csv
item_id,category,description,unit,quantity,material_unit_cost,labor_unit_cost,other_unit_cost
```

```bash
uv run contractor-estimate import-boq output/en/boq.csv --template output/en/estimate.xlsx --output output/imported.xlsx
uv run contractor-estimate import-boq output/en/boq.xlsx --template output/en/estimate.xlsx --output output/imported-xlsx.xlsx
```

Import replaces the BOQ in a new workbook and retains the template's metadata and schedule. The source files are preserved. The template must be valid; raw data must not include extra columns or formula expressions. Validation errors identify the offending field or row and return a nonzero exit status. Limits: 500 items and 30 milestones. Report labels are localised; user-entered descriptions are not translated.

## Engineering design

- **Financial correctness:** Python `Decimal` with `ROUND_HALF_UP` and corresponding Excel `ROUND` formulas. Costs, price before discount, sale net and tax round per line to cents; totals sum rounded rows. Margin = (net − direct costs) / net, not markup. Final-stage payment absorbs the rounding remainder.
- **Separation of concerns:** calculation and validation are independent of spreadsheet IO, CLI and PDF presentation. Customer and internal reports have explicit output fields.
- **Input handling:** schema, numerical ranges, dates, duplicates, limits, XLSX expansion, external links, macros and raw-input formula guards. Imported text is written as a string. This is not a complete hostile-document sandbox.
- **Reproducibility:** locked dependencies via uv, synthetic fixtures, local CLI, test suite and documented decisions.

| Layer | Implementation |
|---|---|
| Domain | `domain.py` — pricing, rounding, validation |
| Input | `io.py` — CSV/XLSX parsing and import |
| Workbook | `workbook.py` — openpyxl, formulas, sheets |
| Reporting | `pdf.py` — ReportLab, pagination, output fields |
| CLI / demo | `cli.py`, `demo.py` — repeatable workflows |

## Verification

```bash
uv run pytest -q
```

The initial release passed **20 local tests** covering reference calculations, validation, input roundtrips, import parity, milestone reconciliation, customer/internal field separation and multi-page output. Workbook totals were independently recalculated in a spreadsheet engine. Both languages' PDF outputs were visually inspected, and an 80-item test verified pagination. No GitHub Actions were required.

See the [verification report](docs/QA.md), [technical architecture](docs/ARCHITECTURE.md) and [public product brief](docs/PRODUCT.md) for details.

## Scope and limitations

This MVP supports one user-defined tax rate and a single selected currency per quote. Changing currency does not perform FX conversion. It is not a tax/legal advisory tool or a certified estimate. BIM/CAD, market-price discovery, arbitrary schema mapping, invoicing, payments, multi-user access and automatic delivery are outside scope.

Microsoft Excel desktop and its print engine were not available during the initial QA; native open/print compatibility should be smoke-tested. The independent spreadsheet engine and OOXML structural checks covered calculation behaviour; the Python report is the supported full-report workflow.

## Portfolio and licensing

This project was developed with AI assistance, guided by a human-approved product requirements document, explicit calculation rules, local testing and review. Published examples are entirely synthetic. The source is shared for portfolio review; no general-purpose software license is declared. Bundled DejaVu Sans fonts retain their [third-party license](src/contractor_estimate/fonts/LICENSE.txt).
