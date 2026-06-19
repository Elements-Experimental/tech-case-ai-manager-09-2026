# BOAMP Opportunity Detector — Specifications

## 1. Product Goal

Build a local POC that helps Elements Accelerate (EA) leadership identify
high-quality public-sector opportunities from BOAMP.

EA helps organizations build valuable AI systems while following Elements'
positive-impact principles. The product must prioritize precision over volume:
a short list of credible calls is more useful than a broad feed of weak matches.

The application must let users:

1. Review active calls ranked by relevance to EA.
2. Understand why each call received its score.
3. Filter results and adjust ranking priorities instantly.
4. Open a call to inspect its full available details.
5. Continue to the official BOAMP notice or buyer documents.

Success means EA leadership can quickly identify calls worth investigating
further. The application supports qualification; it does not decide whether EA
should bid.

### Impact terminology

Elements Impact is Elements' authoritative impact-assessment initiative and uses
a variation of Subjective Well-Being (SWB).

This POC calculates a preliminary `impact_alignment` proxy from BOAMP data. It
is not an SWB measurement or an Elements Impact assessment. Every impact result
must be labelled:

> Estimation préliminaire — non évalué par Elements Impact

## 2. Scope

### In scope

- Retrieve recent BOAMP calls for tenders.
- Keep active calls with a confirmed future deadline.
- Normalize stable BOAMP fields and selected nested details.
- Deduplicate related or repeated notices.
- Score expertise fit, impact alignment, actionability, and urgency.
- Display, filter, sort, and dynamically rerank opportunities.
- Show score evidence, penalties, concerns, and missing information.
- Show detailed notice and lot information when available.
- Optionally enrich a selected opportunity with OpenAI analysis.
- Link to BOAMP and buyer procurement documents.
- Handle loading, empty, partial-data, timeout, and error states.

### Out of scope

- Authentication or persistent user data
- Notifications or automated tender applications
- Production deployment
- Full SWB assessment or Elements Impact integration
- Buyer enrichment from external sources
- Downloading or analyzing procurement attachments
- Determining EA's legal eligibility to bid

## 3. BOAMP Source and Constraints

Use the public Opendatasoft Explore API v2.1:

`https://boamp-datadila.opendatasoft.com/api/explore/v2.1/catalog/datasets/boamp/records`

No authentication is required. BOAMP publishes data twice daily.

Use stable top-level fields for retrieval, list display, and baseline scoring:

- `idweb`
- `objet`
- `nomacheteur`
- `dateparution`
- `datelimitereponse`
- `nature` and `nature_libelle`
- `type_marche_facette`
- `descripteur_code` and `descripteur_libelle`
- `criteres`
- `code_departement` and `code_departement_prestation`
- `procedure_libelle`
- `etat`
- `annonce_lie` and `annonces_anterieures`
- `url_avis`

Parse the schema-dependent `donnees` JSON defensively for:

- Full description
- CPV codes
- Lots
- Place of performance
- Duration and financial values
- SME suitability and EU funding
- Procurement-document or submission URL

BOAMP contains legacy and eForms schemas. Missing or malformed optional fields
must not invalidate an otherwise usable notice. Never expose raw `gestion` or
`donnees` payloads to the frontend.

Exclude by default:

- Award notices and publications that are not active calls for tenders
- Expired calls
- Calls without a confirmed future response deadline

## 4. User Experience and Functional Requirements

All user-facing text must be in French.

### 4.1 Opportunity dashboard

The initial screen must show:

- Product title and purpose
- Visible result count and total candidates evaluated
- BOAMP retrieval time
- Refresh action
- Filters, sorting, and ranking controls
- Opportunities ordered by adjusted relevance score

Each opportunity card must show:

- Adjusted score and text label
- Title and buyer
- Deadline and days remaining
- Contract type and primary descriptors
- Two or three strongest relevance reasons
- BOAMP social/environmental procurement criteria when present
- A clear action to open details

Only calls scoring at least 55 are visible by default.

### 4.2 Filters

Apply filters immediately to the loaded candidate set without another BOAMP
request:

- Free-text search across title, buyer, description, and descriptors
- Minimum adjusted score
- Expertise area
- BOAMP procurement criterion: social, environmental, or unspecified
- Contract type
- Department
- Maximum days until deadline

Show active filters and visible result count. Users must be able to remove one
filter or reset all filters. Resetting filters must not reset ranking weights.

### 4.3 Ranking controls

Users must be able to adjust the relative weight of:

- Expertise fit
- Preliminary impact alignment
- Actionability
- Deadline urgency

Changing a weight must recalculate scores and reorder results immediately in the
browser. Do not call the backend. Normalize non-zero weights to 100%. Reject or
restore defaults for an all-zero configuration.

Provide a “Restore EA defaults” action.

Filtering removes results. Ranking changes their score and order but does not
remove them.

### 4.4 Sorting

Support:

- Adjusted relevance, descending
- Publication date, newest first
- Deadline, soonest first

For equal adjusted scores, use the earliest deadline and then newest
publication date.

### 4.5 Opportunity details

Open details in a wide HeroUI Drawer or Modal. Closing it must preserve list
position, filters, sorting, and ranking settings.

Display:

- Title, buyer, location, publication date, deadline, and days remaining
- Full available description
- Procedure, contract type, descriptors, and CPV codes
- Lots, duration, financial values, SME suitability, and EU funding when
  available
- All four dimension scores
- Score reasons, penalties, concerns, and missing information
- Preliminary impact evidence, confidence, and mandatory disclaimer
- BOAMP procurement criteria
- Links to BOAMP and buyer procurement documents

Omit unavailable sections or label values “Non renseigné”. Never render raw
JSON, `null`, or `undefined`.

External links must open in a new tab and identify BOAMP as the source of truth.

When OpenAI analysis is available, show an “Analyser avec l’IA” action in the
detail view. While running, show localized progress and disable duplicate
requests. Render the returned summary, evidence, risks, review questions, and
confidence in a clearly labelled “Analyse générée par IA” section. If no API key
is configured, keep the deterministic analysis available and show a concise
configuration message instead of an error page.

### 4.6 Refresh and states

On initial load, show a clear loading state. During later refreshes, keep current
results visible, show progress, and disable duplicate refresh requests.

After a successful refresh, replace the candidate set, preserve current
controls, and update the retrieval time. If refresh fails, retain existing
results and show a warning.

Distinguish:

- Initial loading
- Refreshing
- Successful results
- No sufficiently relevant calls
- No results matching current filters
- BOAMP timeout or failure
- Partial results caused by malformed records

## 5. Relevance Model

The backend calculates four deterministic scores from 0 to 100. The frontend
calculates the adjusted weighted score.

### 5.1 Expertise fit

Match title, description, lot descriptions, descriptors, and CPV codes
case-insensitively and accent-insensitively.

Expertise groups:

- AI: artificial intelligence, generative AI, agents, automation, machine
  learning, NLP
- Data: data strategy, governance, open data, platforms, visualization,
  interoperability, APIs
- Digital transformation: modernization, dematerialization, digital services
- Responsible and sovereign technology: responsible digital, responsible AI,
  sovereignty, cybersecurity, privacy, open source
- Product and UX: user research, service design, accessibility
- Consulting and adoption: strategy, AMOA, change management, training,
  acculturation

Do not award meaningful points for generic words such as “service”,
“innovation”, or “digital” without stronger context. Cap repeated matches from
one group and reward matches across complementary groups.

### 5.2 Preliminary impact alignment

Assess only evidence present in the notice.

Positive-alignment themes:

- Health, wellbeing, and prevention
- Education, skills, and access to knowledge
- Accessibility, inclusion, employment, and reduced inequality
- Improved access to public or essential services
- Climate resilience, energy transition, waste reduction, sustainable mobility,
  biodiversity, and environmental protection
- Responsible AI, privacy, digital sovereignty, and technology governance
- Explicit BOAMP social or environmental procurement criteria

Rules:

- Give strongest weight to concrete project outcomes and beneficiaries in the
  title, description, or lots.
- Treat BOAMP social/environmental criteria as supporting evidence only.
- Do not infer impact from the buyer's identity.
- Give little or no credit to unsupported words such as “responsible” or
  “sustainable”.
- Missing evidence produces a neutral, low-confidence result, not a
  negative-impact classification.
- Surface potentially harmful, surveillance-heavy, or socially sensitive uses
  as concerns.

Return an impact confidence of `low`, `medium`, or `high`, supporting evidence,
ambiguities, and possible adverse effects.

### 5.3 Actionability

Reward:

- Service-oriented consulting, design, implementation, or training work
- Confirmed deadline and useful notice detail
- Scope compatible with EA's capabilities
- Available lots, buyer documents, duration, or financial information

Penalize or exclude:

- Construction and public works
- Hardware-only or commodity purchases
- Catering, cleaning, vehicles, insurance, routine maintenance, medical
  supplies, and unrelated equipment
- Incidental use of AI or digital terminology
- Insufficient information or scope clearly outside EA's capabilities

### 5.4 Urgency

Reward calls with enough time remaining to respond. Do not reward expired or
impractically close deadlines. Keep urgency less influential than strategic fit.

### 5.5 Weighted score

Default weights:

| Dimension | Weight |
| --- | ---: |
| Expertise fit | 45% |
| Impact alignment | 30% |
| Actionability | 20% |
| Urgency | 5% |

The adjusted score is the normalized weighted average, rounded to the nearest
integer and clamped to 0–100.

Labels:

- `75–100`: highly relevant
- `55–74`: worth reviewing
- `<55`: weak match

Return structured reasons and penalties, not only numbers. Deduplicate using
`idweb`, linked notices, and normalized buyer/title; retain the newest active
version.

## 6. Technical Architecture

### 6.1 Required stack

Backend:

- Python 3.12+
- FastAPI, Uvicorn, Pydantic
- `httpx` for asynchronous BOAMP requests
- Official `openai` Python SDK for optional AI analysis
- `pytest` and `respx` or `httpx.MockTransport`

Frontend:

- React 19 and Vite 8 using the existing JavaScript/JSX project
- HeroUI v3.2.1
- Tailwind CSS v4 with `@tailwindcss/vite`
- Built-in React state/hooks and native `fetch`

Do not add Redux, Axios, another component library, or HeroUI v2.

Install:

```bash
npm install @heroui/react@3.2.1 @heroui/styles@3.2.1
npm install --save-dev tailwindcss@^4 @tailwindcss/vite@^4
```

Configure both `react()` and `tailwindcss()` in `vite.config.js`.

Import styles in this exact order:

```css
@import "tailwindcss";
@import "@heroui/styles";
```

### 6.2 Mandatory HeroUI documentation

Before frontend implementation, the coding agent must read:

- `https://heroui.com/react/llms-full.txt`
- `https://heroui.com/react/llms-components.txt`
- `https://heroui.com/react/llms-patterns.txt`

Use only HeroUI v3 exports, props, and composition patterns documented there.
Check component-specific documentation before using Drawer, Modal, Select,
Slider, Table, or Toast. Record the consulted URLs in the delivery notes. Do
not bundle these files with the application.

### 6.3 Backend design

Separate:

- FastAPI routes and response mapping
- BOAMP query and HTTP client
- Normalization and nested-data extraction
- Relevance scoring
- Deduplication
- Configuration constants

Routes must not contain parsing or scoring logic.

Fetch a bounded set of 100–300 recent candidate notices using server-side date,
notice-type, deadline, and contract-type filters. Define the exact limit,
lookback period, and connection/response timeouts as constants.

Translate BOAMP failures into the API errors below without exposing stack traces
or raw upstream responses.

### 6.4 Frontend design

Separate:

- API client
- Dashboard and data-loading state
- Filter controls
- Ranking controls
- Opportunity list and card
- Opportunity details
- Score breakdown
- Pure filtering, ranking, sorting, and formatting utilities

Do not store derived filtered or sorted results separately. Calculate them from
the candidate set and current controls, using `useMemo` where useful.

Only load and refresh actions call the backend. Filtering, ranking, sorting, and
details are client-side.

Do not implement the entire backend in `main.py` or the entire frontend in
`App.jsx`.

### 6.5 Optional OpenAI analysis

After the deterministic core works, implement on-demand AI analysis for an
opportunity when an OpenAI API key is available.

Before implementing or running this feature, the coding agent must ask the user
to configure an API key as the `OPENAI_API_KEY` environment variable. The user
must not be asked to paste the key into source code, the frontend, committed
files, or documentation.

Configuration:

- `OPENAI_API_KEY`: required to enable AI analysis
- `OPENAI_MODEL`: optional; default to `gpt-5.5`

Use the official OpenAI Python SDK, the Responses API, and Structured Outputs
with a Pydantic response model.

Consult the current official documentation before implementation:

- `https://developers.openai.com/api/docs/guides/latest-model`
- `https://developers.openai.com/api/docs/guides/structured-outputs`
- `https://help.openai.com/en/articles/5112595-best-practices-for-api-key-safety`

The AI analysis must return:

- Concise opportunity summary
- Expertise-fit evidence
- Preliminary impact-alignment evidence
- Risks, ambiguities, and missing information
- Suggested questions for human review
- Confidence: `low`, `medium`, or `high`

The model receives only the normalized notice fields needed for analysis. Do not
send contact details or unrelated personal data from the raw BOAMP payload.

AI analysis is advisory:

- It must not replace the deterministic score or silently change ranking.
- It must carry the same Elements Impact disclaimer.
- The UI must identify it as generated analysis.
- Model failures, timeouts, unavailable model access, or a missing API key must
  not break deterministic search and ranking.
- Do not call OpenAI automatically for every result. Trigger analysis only when
  the user requests it from the opportunity detail view.
- Cache completed analyses in process memory for the current session to avoid
  duplicate calls.

## 7. API and Data Contract

### `GET /health`

Returns `200` without calling BOAMP:

```json
{"status": "ok"}
```

### `GET /api/opportunities`

Optional query parameters:

- `published_since`: ISO date
- `candidate_limit`: integer capped by the backend

Responses:

- `200`: success, including an empty result
- `422`: invalid query parameters
- `502`: invalid BOAMP response or upstream failure
- `504`: BOAMP timeout

Calling this endpoint again refreshes data; no separate refresh endpoint is
required.

Response:

```text
opportunities: Opportunity[]
candidate_count: integer
returned_count: integer
retrieved_at: ISO datetime
source: "BOAMP"
upstream_warning: string | null
default_ranking_weights:
  expertise_fit: number
  impact_alignment: number
  actionability: number
  urgency: number
```

### Opportunity

```text
id: string
title: string
description: string | null
buyer: string
publication_date: ISO date
submission_deadline: ISO datetime
days_remaining: integer
departments: string[]
location: string | null
contract_type: string | null
procedure_type: string | null
descriptors: string[]
cpv_codes: string[]
procurement_criteria: string[]
lots: OpportunityLot[]
duration: string | null
estimated_value: string | null
eu_funded: boolean | null
sme_suitable: boolean | null
source_url: URL
procurement_document_url: URL | null
score_dimensions:
  expertise_fit: integer
  impact_alignment: integer
  actionability: integer
  urgency: integer
impact_confidence: "low" | "medium" | "high"
score_reasons: ScoreReason[]
score_penalties: ScoreReason[]
concerns: string[]
missing_information: string[]
```

Use `"Acheteur non renseigné"` as the buyer fallback. Arrays must be empty
rather than null.

### `POST /api/opportunities/{id}/ai-analysis`

Generate an on-demand OpenAI analysis for an opportunity from the latest loaded
candidate set.

Responses:

- `200`: structured AI analysis
- `404`: opportunity is not in the current candidate set
- `503`: `OPENAI_API_KEY` is missing or OpenAI is unavailable
- `504`: OpenAI request timed out

Never return the API key, raw OpenAI response, chain-of-thought, or internal
prompt. Return only the validated structured analysis.

## 8. UI and UX Requirements

Use HeroUI v3 accessible primitives for buttons, search/input, selects, sliders,
chips/tags, cards/surfaces, tooltips, loading indicators, alerts, empty states,
and Drawer/Modal. Confirm exact exports in the HeroUI LLM documentation.

### Layout

- Desktop: persistent header, control column or region, and main card list
- Mobile: single-column cards; filters and ranking controls in a Drawer
- Usable at approximately 360 px, 768 px, and 1280 px
- No horizontal scrolling for primary content

### Visual hierarchy

Cards prioritize:

1. Score and label
2. Title
3. Buyer and deadline
4. Relevance reasons
5. Procurement metadata

Use progressive disclosure: concise cards, complete details in the overlay.
Avoid decorative charts or unrelated dashboard widgets.

### Styling

- Use HeroUI semantic theme tokens instead of hard-coded component colors.
- Create a restrained EA theme with neutral surfaces and one accent color.
- Do not convey score or confidence by color alone.
- Light mode is required; dark mode is optional.
- Keep typography, spacing, radius, and elevation consistent.

### Interaction and accessibility

Target WCAG 2.1 AA:

- Visible labels and keyboard focus
- Correct semantic headings and landmarks
- Keyboard-operable filters, sliders, cards, overlays, and links
- Focus moves into overlays and returns to the trigger on close
- Accessible status/error announcements
- Sufficient contrast and no color-only meaning
- Mobile-appropriate touch targets
- Respect `prefers-reduced-motion`

Dates use French formatting with the year. Deadlines show both the date and a
relative label such as “12 jours restants”.

## 9. Non-Functional Requirements

- Local, stateless operation; BOAMP requires no credentials
- OpenAI API keys remain server-side and are read only from
  `OPENAI_API_KEY`
- `.env` files and secrets must be gitignored
- Explicit BOAMP connection and response timeouts
- Explicit OpenAI response timeout
- Graceful handling of missing fields and malformed records
- Useful backend logs without personal data or raw notice dumps
- Client-side filtering and reranking must feel immediate
- No live BOAMP or OpenAI calls in automated tests

## 10. Acceptance Criteria

- The dashboard returns only active calls with confirmed future deadlines.
- Initial results are ranked using the default weights and hide scores below 55.
- Filters, sorting, and ranking changes update without a backend request.
- Adjusting weights changes adjusted scores and order; restoring defaults works.
- Every score exposes reproducible dimensions, reasons, and penalties.
- Impact displays evidence, confidence, concerns, and the mandatory disclaimer.
- Missing impact evidence produces a neutral, low-confidence result.
- Details show normalized data without raw JSON or literal null values.
- Closing details preserves controls and list position.
- BOAMP and procurement links open the correct external pages.
- Initial BOAMP failure shows a retryable error.
- Refresh failure keeps previous results visible.
- One malformed notice does not prevent valid notices from loading.
- Backend starts and `/health` returns `200`.
- Backend tests, frontend lint, and frontend production build pass.
- The UI works with keyboard navigation and at mobile, tablet, and desktop
  widths.
- HeroUI v3.2.1 and Tailwind v4 are installed and configured as specified.
- Without `OPENAI_API_KEY`, all deterministic functionality works and the AI
  action explains how to enable it.
- With a valid key, requesting AI analysis returns validated structured content
  and does not alter the deterministic ranking.
- OpenAI failure or timeout produces a local error state without losing notice
  details or search results.

## 11. Tests and Delivery

Required automated tests:

- Scoring rules and weighted-score calculation
- BOAMP normalization for eForms, legacy, and missing-field records
- Deduplication
- API success, validation, timeout, and upstream failure using mocked BOAMP
- OpenAI analysis success, missing-key, invalid-output, and timeout behavior
  using a mocked SDK client
- Frontend filtering, sorting, and ranking utilities
- One frontend interaction covering controls and opening details

### Required root README

Create or replace the repository-root `README.md` with a short global guide. It
must describe how to run the complete project from a fresh checkout and include:

- Prerequisites: Python 3.12+, `uv`, Node.js, and npm
- Backend installation and startup commands
- Frontend installation and startup commands
- The local backend and frontend URLs
- Optional OpenAI setup using `OPENAI_API_KEY` and `OPENAI_MODEL`
- Test, lint, and production-build commands
- Installed HeroUI and Tailwind versions
- HeroUI LLM documentation URLs consulted
- Known POC limitations

Keep the README operational and concise. Do not duplicate the product
specification or architectural rationale.

At minimum, document these commands:

```bash
cd backend
uv sync
uv run uvicorn src.main:app --reload
```

```bash
cd frontend
npm install
npm run dev
```

Also document `uv run pytest`, `npm run lint`, and `npm run build`.

Future improvements, not part of implementation: persistence, alerts, user
feedback, configurable scoring dictionaries, semantic ranking, and Elements
Impact integration.
