# Contractor Estimate Generator

**Spreadsheet-first estimation, reproducible PDF output.** A self-contained, bilingual portfolio project simulating a boutique hotel renovation. All names, prices, quantities and terms are synthetic. It is not a commissioned client project, certified estimate or tax/legal advice.

![Pricing workbook preview](docs/pricing-preview.png)

| Input | Processing | Output |
|---|---|---|
| Editable Excel, structured CSV/XLSX BOQ | Decimal calculation, field validation, milestone reconciliation | Printable Excel customer sheet, customer-only PDF, separate internal report |

## Quick start

Requires Python 3.11+ and [uv](https://docs.astral.sh/uv/). No API keys, paid service, macro or online account is required. Dependencies are downloaded on initial setup.

```bash
uv sync --locked
uv run contractor-estimate demo --lang EN --currency USD --out output/en
uv run contractor-estimate demo --lang PL --currency PLN --out output/pl
uv run contractor-estimate validate output/en/estimate.xlsx
uv run contractor-estimate render output/en/estimate.xlsx --out output/revised
uv run contractor-estimate import-boq output/en/boq.csv --template output/en/estimate.xlsx --output output/imported.xlsx
uv run contractor-estimate import-boq output/en/boq.xlsx --template output/en/estimate.xlsx --output output/imported-xlsx.xlsx
uv run pytest -q
```

Open `estimate.xlsx`, edit the blue input cells on Project, BOQ and Schedule, and save it. Excel calculates the workbook locally. Use **only** the Proposal sheet for native PDF printing; the workbook contains sensitive costing data and must not be sent to a customer. Python creates the full, separate PDF outputs without relying on cached Excel formula results. Changing the number of items/milestones may require adjusting the native print area and stage block; the Python output automatically paginates. Python is the recommended full PDF path.

## Structure

- Project: metadata, language EN/PL, currency USD/EUR/PLN, markup %, discount %, tax %, scope, exclusions, terms and brand accent hex.
- BOQ: fixed technical headers on hidden row 4, localised display headers row 5; input rows 6–505, columns A–H. Columns I–M contain formula calculations.
- Pricing: aggregate cost, sales, tax, gross and margin; initial category list is editable. Update the category list if you add categories manually (Python reports derive it dynamically).
- Schedule: input rows 6–35; stage shares must add to 100%; the final stage receives the rounding remainder.
- Proposal: customer-facing fields and sales prices only, linked to source values. Internal: private cost and reconciliation summary.

**BOQ input:** CSV UTF-8 (comma delimiter, dot decimal separator) or a standalone XLSX with stable header row 1 in the BOQ sheet (or first sheet). The demo makes both. Columns, in exact order:

```csv
item_id,category,description,unit,quantity,material_unit_cost,labor_unit_cost,other_unit_cost
```

Do not insert extra columns or formula expressions into raw input. Imported values are validated before new workbook creation. The source files are preserved. Missing or invalid input yields a row/field error and nonzero exit status. The template must itself be valid; import replaces its BOQ and retains metadata and schedule. Up to 500 items and 30 stages. Labels and report formats switch based on Project.language; user-entered descriptions are not translated. One selected currency for the entire estimate; no FX conversion.

Optional logo: add `--logo path/to/logo.png` when rendering (PNG/JPEG, max 2 MB / 4 megapixels). Accent from Project.brand_color. The bundled subset of DejaVu Sans supports the intended Latin and Polish character repertoire; see its license in `src/contractor_estimate/fonts/LICENSE.txt`.

## Calculation contract

All money uses Python Decimal with ROUND_HALF_UP, and corresponding Excel ROUND formulas. Costs, price before discount, sale net and tax each round to cents per item; gross = net + tax. Totals sum rounded rows. Margin = (net − direct costs) / net, not markup. Rates are user-supplied; the MVP supports one tax rate per estimate. No inference of applicable legal rates. Stages are calculated on gross and the final amount reconciles to cents. See [product brief](docs/PRODUCT.md) and [technical design](docs/ARCHITECTURE.md).

## Illustrative output

The synthetic English demo has 12 line items, 3 milestones and gross **29,119.50 USD**. Switching currency does not perform conversion. Exported report previews: [customer offer](examples/en/proposal_DEMO-HOTEL-001_en.pdf), [internal report](examples/en/internal_DEMO-HOTEL-001_en.pdf), [Polish offer](examples/pl/proposal_DEMO-HOTEL-001_pl.pdf). All examples are fictional. To avoid accidentally revealing real-project data, never publish customer workbooks, internal reports or terms.

![Example English PDF pages](docs/pdf-preview.png)

## Scope and limitations

This MVP is not a full construction estimating suite: no BIM, tax rules engine, live exchange rates, flexible schema mapping, invoice/payment system, or multi-user server. Actual Microsoft Excel desktop/printing is not available in the test environment; workbook formula recalculation was checked in a separate spreadsheet engine, file structure checked by openpyxl, and PDFs rendered and visually inspected. Native Excel open/reprint should be smoke-tested on the user's machine before release. Python PDF is the reliable full-report workflow. Tests and QA were run locally, without GitHub Actions. Source and the synthetic examples are available in this repository.

**AI-assisted development:** this project was implemented with AI assistance from a human-approved PRD, with explicit calculation rules, local test evidence and transparent limitations. All outputs are synthetic. The source code is published for portfolio review; no general-purpose software license is declared at present. Third-party fonts retain their own license.
