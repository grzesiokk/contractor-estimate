# Product brief

**Version:** MVP 1.0 · **Data:** synthetic construction project

## Problem
Small contractors frequently convert bills of quantities (BOQs) into customer quotations. Copying figures between spreadsheets and documents creates avoidable calculation errors, inconsistent revisions and potential disclosure of internal costs.

## Product goal
An offline spreadsheet-first estimation workflow that produces a reusable Excel workbook and two clearly separated PDF reports. The customer receives prices, scope, schedule and commercial terms. The contractor retains the underlying costs and profitability calculations. The sample scenario is a fictional boutique hotel renovation, not commissioned client work.

## Intended users
- Estimator: enter or import quantities, unit costs and rates.
- Project manager: review scope, exclusions, milestones and payment shares.
- Business owner: review cost and profitability in the internal report.
- Investor: receive a transparent sales quotation without internal costing fields.

## MVP scope

| Requirement | Acceptance evidence |
|---|---|
| Editable Excel template | Formula-based calculations and highlighted inputs |
| Structured CSV/XLSX BOQ import | Identical calculation for equivalent input formats; source preserved |
| Local Python CLI | Repeatable generation through uv with locked dependencies |
| Bilingual EN/PL | Localised labels, Polish glyphs, currency formatting |
| USD/EUR/PLN | One currency per quote; no exchange-rate conversion |
| Cost and pricing model | Material, labour and other cost, markup, discount, tax and margin |
| Milestones | Payment shares total 100%; rounded amounts reconcile to gross |
| Customer PDF | Clear summary, line prices, schedule and terms; no internal costing columns |
| Internal PDF | Explicitly labelled costs and profitability report |
| Input validation | Invalid numbers, missing fields, duplicate IDs and invalid shares rejected |
| Reproducible demo | Synthetic examples, documented commands and local tests |

## Design decisions

- Excel provides an accessible user interface; Python independently calculates from raw input to avoid stale formula caches and reliably generates both PDF types.
- Pricing uses per-line Decimal half-up rounding, corresponding Excel formulas and one configurable tax rate. Markup and margin are separate.
- Stable technical import keys remain language independent. Human-facing headings switch between EN and PL. User-supplied descriptions are not automatically translated.
- Output views are separated by explicit fields, not visually hidden columns. The workbook is for internal use; publish only the customer PDF when working with actual estimates.
- No cloud service, paid API, macros, user accounts or automated payments are required.

## Acceptance criteria

The reference calculation produces the expected exact cent values; equivalent CSV and XLSX inputs agree; invalid inputs produce a descriptive error; milestone payments sum to gross; multi-page PDF output retains every item; customer output does not contain internal costing fields; sample files have readable, consistent formatting; and the project can be reproduced locally using the documented uv commands. Native desktop Excel printing is a separate manual compatibility check; the Python report is the supported full-report workflow.

## Non-goals
BIM/CAD, automated market-price discovery, tax advice, exchange-rate conversion, arbitrary spreadsheet mapping, full ERP, invoicing, payments, multi-user access, and automated delivery to customers.

Further technical information: [architecture](ARCHITECTURE.md) and [verification](QA.md).
