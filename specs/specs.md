# BOAMP Opportunity Detector — Specifications

## 1. Objective

Elements Accelerate (EA) needs a more scalable way to identify public-sector
business opportunities aligned with its expertise and values. Today, monitoring
and assessing calls for tenders is a manual and fragmented process. This creates
a risk that valuable opportunities are missed and requires time to review many
notices that are not a good fit.

The objective of this POC is to build an application that retrieves public
procurement notices from BOAMP and helps EA leadership quickly identify the
opportunities most relevant to Elements Accelerate.

Elements Accelerate helps organizations build AI systems that generate value
while adhering to Elements' core principle of positive impact. Elements seeks to
work with organizations whose activities benefit society.

Impact assessment at Elements is handled by a separate initiative named
Elements Impact. Elements Impact uses a variation of Subjective Well-Being
(SWB), a framework based on people's reported experience of their own
well-being, to evaluate impact for this mission.

This POC must still estimate whether an opportunity appears aligned with
Elements' positive-impact orientation. This estimate is a preliminary
BOAMP-based impact proxy, not an Elements Impact assessment. It helps leadership
prioritize calls for further review but must not claim to measure the actual
impact that a project will have on people's well-being.

The application must:

- Retrieve recent public procurement notices from BOAMP.
- Evaluate each notice against explicit business, technical, and preliminary
  impact-relevance criteria.
- Prioritize precision over volume: a smaller set of strong opportunities is
  preferable to a large set containing weak matches.
- Rank the selected opportunities so that the strongest matches appear first.
- Explain why each opportunity was selected, allowing EA leadership to
  understand and challenge the result.
- Present the results in a clear interface suitable for rapid opportunity
  review and decision-making.

This specification is the complete implementation brief for the coding agent.
It must describe the business rules, functional behavior, technical
architecture, data contracts, interface expectations, and acceptance criteria
required to build and verify the POC without relying on additional unstated
context.

The POC is successful when EA leadership can open the application, review a
short and prioritized list of current BOAMP notices, understand why each notice
is relevant to EA's expertise and positive-impact orientation, and identify
credible opportunities worth investigating further. Success is based primarily
on the quality and explainability of the selected opportunities, not on the
number of notices returned.

## 2. Business Context

The primary users are EA leadership and, secondarily, members of its business
development team. They need to decide which public calls deserve further
investigation without manually reading a large, unfiltered BOAMP feed.

The intended workflow is:

1. Open the dashboard and review a short list of active, ranked calls.
2. Filter the list or adjust the ranking priorities to reflect the current
   business-development focus.
3. Open a promising call and inspect its scope, buyer, deadline, lots, business
   fit, procurement criteria, and potential concerns.
4. Follow the source link to BOAMP or the buyer's procurement documents when
   the opportunity warrants deeper investigation.

An opportunity is relevant when it satisfies most of the following conditions:

- It is an active call for tenders with a known future response deadline.
- Its scope matches EA's ability to deliver consulting, design, implementation,
  or support services.
- It concerns one or more of EA's areas of expertise:
  - AI, generative AI, and agentic systems
  - Data platforms, data strategy, open data, and data visualization
  - Digital transformation and digital services
  - Digital sovereignty, cybersecurity, and responsible technology
  - Product design, UX, and service design
  - Change management, training, and human adoption of AI
- The engagement appears realistically actionable for EA rather than being
  primarily a hardware purchase, construction project, or unrelated commodity
  procurement.

BOAMP may identify social or environmental procurement criteria on a notice.
These fields describe conditions or criteria within the procurement process;
they are not an Elements Impact assessment and must not be presented as one.
They may contribute as one signal to the preliminary impact proxy, alongside
the stated purpose and beneficiaries of the project.

### 2.1 Relationship with Elements Impact

Elements Impact is the authoritative mechanism for evaluating whether a project
aligns with Elements' impact mission. Its methodology uses a variation of
Subjective Well-Being (SWB).

For this POC:

- No SWB questionnaire, SWB indicator, or Elements Impact calculation is
  implemented.
- The application calculates a clearly labelled `impact_alignment` proxy from
  the limited information available in BOAMP.
- The proxy may use explicit procurement criteria and project-purpose signals,
  but must not infer impact from the buyer's identity alone.
- The proxy describes apparent alignment and confidence; it does not certify
  that an opportunity is positively impactful.
- A future integration may send qualified opportunities to Elements Impact for
  a separate SWB-based assessment.
- The interface must display both “Estimation préliminaire” and “Non évalué par
  Elements Impact” so users understand the distinction.

## 3. Scope

### 3.1 In Scope

- Query the public BOAMP API for recent calls for tenders.
- Prefer active service contracts with a confirmed future deadline.
- Normalize stable top-level BOAMP fields and selected details from the nested
  `donnees` JSON field.
- Score opportunities using explicit expertise, preliminary impact alignment,
  actionability, and urgency criteria.
- Display a short, ranked list of strong opportunities.
- Let users filter results and adjust ranking priorities without reloading the
  page.
- Recalculate and reorder results when ranking settings change.
- Display a detailed view of each call.
- Explain positive score contributions, penalties, missing information, and
  potential concerns.
- Link to the original BOAMP notice and, when available, the buyer's procurement
  documents.

### 3.2 Out of Scope

- Authentication
- Automated tender applications
- Notifications
- Persistent user accounts
- Production deployment
- LLM-based analysis
- Exhaustive BOAMP coverage
- Buyer enrichment from external data sources
- Integration with Elements Impact or a full SWB-based impact evaluation
- Subjective Well-Being questionnaires or calculations
- Automatic determination that EA is legally or operationally eligible to bid
- Downloading or analyzing attached procurement documents
- Saving opportunities, user preferences, or review decisions across sessions

## 4. Assumptions and Constraints

- The BOAMP API is public and does not require authentication.
- Use the Opendatasoft Explore API v2.1 dataset:
  `https://boamp-datadila.opendatasoft.com/api/explore/v2.1/catalog/datasets/boamp/records`.
- BOAMP states that its data is published twice daily, seven days per week. The
  application is a discovery interface, not a real-time procurement system.
- The dataset contains notices from multiple BOAMP schemas. Since January 31,
  2024, European notices use eForms, while older records use different nested
  structures.
- Stable top-level fields must be the primary source for list and ranking data.
  Parsing of the nested `donnees` field must be defensive and optional.
- A missing field must not cause the complete response or interface to fail.
- A missing deadline is not evidence that a call is still open. For this
  precision-first POC, exclude calls without a confirmed future deadline by
  default.
- The `criteres` field may contain `sociaux` or `environnementaux`. It is a useful
  impact-alignment signal but is neither required nor sufficient to establish
  positive impact.
- `nature` and deadline filters must distinguish active calls from award notices,
  expired notices, and other publications.
- The implementation must use the existing Python/FastAPI backend and React/Vite
  frontend.
- The application runs locally, is stateless, and requires no secrets.
- The user interface is in French. Internal code and API field names may be in
  English.
- The application must degrade gracefully when BOAMP is slow, unavailable, or
  returns malformed records.

## 5. User Stories

### 5.1 Discover Relevant Calls

As an EA leader, I want to see a concise list of current calls ranked by their
fit with EA, so that I can focus on promising opportunities rather than scan
the complete BOAMP feed.

Acceptance notes:

- Only active calls with a future deadline are shown by default.
- Results are initially ordered by the default EA relevance score.
- The initial list favors precision and may contain only a small number of
  results.
- Each result shows enough context to decide whether it deserves inspection.

### 5.2 Understand the Ranking

As an EA leader, I want to understand why a call is ranked highly or poorly, so
that I can trust, challenge, and refine the recommendation.

Acceptance notes:

- Each call shows separate expertise-fit, impact-alignment, actionability, and
  urgency contributions.
- Matched signals and applied penalties are written in plain language.
- Missing or uncertain information is explicitly identified.
- The interface never presents the score as an objective guarantee that EA
  should bid.

### 5.3 Filter the Opportunity List

As an EA leader, I want to filter the calls, so that I can investigate a
particular market, location, deadline range, or type of work.

Required filters:

- Free-text search across title, buyer, description, and descriptors
- Minimum relevance score
- Expertise area
- BOAMP procurement criteria: social, environmental, or not specified
- Contract type
- Department
- Maximum number of days until the deadline

Filters apply immediately to the already loaded candidate set. Active filters
are visible, can be individually removed, and can all be reset.

### 5.4 Adjust Ranking Priorities

As an EA leader, I want to adjust the ranking settings on the fly, so that I can
explore opportunities according to different strategic priorities.

The interface provides controls for the relative importance of:

- Expertise fit
- Preliminary impact alignment
- Actionability for EA
- Deadline urgency

Changing a ranking weight must immediately recalculate scores and reorder the
visible calls without making another BOAMP request. The settings apply only to
the current browser session. A “Restore EA defaults” action restores the
default weights.

Filtering and ranking are distinct:

- Filters remove calls from the visible result set.
- Ranking weights change scores and ordering but do not remove calls.

### 5.5 Sort Results

As an EA leader, I want to override the relevance ordering, so that I can also
review calls by publication date or response deadline.

Supported sort modes:

- Adjusted relevance score, descending
- Publication date, newest first
- Response deadline, soonest first

### 5.6 Inspect a Call

As an EA leader, I want to open a call and see its available details, so that I
can assess whether it warrants deeper investigation.

The detail view must show:

- Title, buyer, location, publication date, and response deadline
- Days remaining until the deadline
- Full available description
- Contract type, procedure, descriptors, and CPV codes
- Lots, when they can be extracted reliably
- Contract duration and financial amounts, when available
- Social and environmental procurement criteria
- Preliminary impact-alignment score, reasons, and confidence
- Impact status: “Estimation préliminaire — non évalué par Elements Impact”
- Expertise-fit, impact-alignment, actionability, and urgency breakdown
- Matched signals, penalties, missing information, and concerns
- Original BOAMP link
- Buyer procurement-document or submission link, when available

The detail view may be a route or a large modal/drawer, but it must be directly
accessible from every result and closable without losing current filters and
ranking settings.

### 5.7 Continue to the Official Source

As an EA leader, I want to open the official notice and procurement documents,
so that I can verify the information and continue the qualification process.

External links open in a new tab and are clearly identified as external. BOAMP
remains the source of truth.

### 5.8 Refresh Opportunities

As an EA leader, I want to refresh the source data, so that I can review the
latest calls available from BOAMP.

Refreshing shows progress, prevents duplicate requests, preserves the current
controls where practical, and displays the retrieval time after completion.

### 5.9 Handle Incomplete or Unavailable Data

As a user, I want clear feedback when data is missing or BOAMP is unavailable,
so that I know whether the absence of results is meaningful.

The interface distinguishes:

- Loading
- Refreshing while existing results remain visible
- No calls matching the current filters
- No sufficiently relevant calls found
- BOAMP unavailable or timed out
- Partial results containing incomplete records

## 6. Relevance Model

### 6.1 Input Fields

- `idweb`: stable notice identifier
- `objet`: short notice summary
- `nomacheteur`: buyer name
- `dateparution`: publication date
- `datelimitereponse`: submission deadline
- `nature` and `nature_libelle`: notice type
- `type_marche_facette`: services, supplies, or works
- `descripteur_code` and `descripteur_libelle`: BOAMP categories
- `criteres`: social or environmental procurement criteria
- `code_departement`: publication or buyer department
- `code_departement_prestation`: performance department, when available
- `procedure_libelle`: procurement procedure
- `etat`: notice state
- `annonce_lie` and `annonces_anterieures`: linked notices
- `url_avis`: official BOAMP URL
- `donnees`: schema-dependent JSON used defensively for:
  - Full description
  - CPV codes
  - Lots
  - Place of performance
  - Contract duration
  - Estimated or maximum values
  - SME suitability
  - EU funding
  - Procurement-document and submission URLs

The scoring service must not depend on any optional nested field being present.

### 6.2 Positive Criteria

Evaluate positive signals in the title, description, lot descriptions,
descriptors, and CPV codes. Matching is case- and accent-insensitive.

Expertise groups include:

- AI: intelligence artificielle, IA, IA générative, agent, automatisation,
  machine learning, NLP, traitement automatique du langage
- Data: données, data, open data, plateforme de données, gouvernance des
  données, visualisation, interopérabilité, API
- Digital transformation: transformation numérique, dématérialisation,
  modernisation, service numérique, innovation numérique
- Responsible and sovereign technology: numérique responsable, IA responsable,
  souveraineté numérique, cybersécurité, logiciel libre, protection des données
- Product and UX: UX, expérience utilisateur, design de service, recherche
  utilisateur, accessibilité numérique
- Consulting and adoption: conseil, accompagnement, assistance à maîtrise
  d'ouvrage, stratégie, conduite du changement, formation, acculturation

### 6.3 Preliminary Impact Alignment

The POC estimates apparent alignment with Elements' positive-impact orientation
using only evidence contained in the notice. This is not an SWB measurement and
must be labelled as a preliminary proxy.

Positive impact-alignment groups include:

- Healthcare, wellbeing, prevention, and quality of care
- Education, skills, research, and access to knowledge
- Accessibility, inclusion, employment, and reduction of inequalities
- Improvement of public services and access to essential services
- Environmental protection, climate resilience, energy transition, waste
  reduction, sustainable mobility, and biodiversity
- Responsible AI, digital responsibility, privacy, digital sovereignty, and
  technology governance
- Explicit BOAMP social or environmental procurement criteria

Evidence rules:

- Stronger evidence comes from the project title, full description, and lot
  descriptions.
- BOAMP social or environmental criteria provide supporting evidence but do not
  establish impact on their own.
- Generic words such as “responsible,” “sustainable,” or “innovation” receive
  little or no credit without a concrete beneficiary or outcome.
- The buyer's identity alone does not provide impact points.
- Missing impact evidence results in a low-confidence or neutral score, not a
  negative-impact conclusion.
- Potentially harmful, surveillance-heavy, or socially sensitive use cases must
  be surfaced as concerns rather than automatically classified as positive.

The score explanation must identify:

- Detected intended beneficiaries or positive outcomes
- Source text or metadata supporting each signal
- Ambiguities or possible adverse effects
- Confidence level: `low`, `medium`, or `high`
- The disclaimer “Estimation préliminaire — non évalué par Elements Impact”

### 6.4 Negative Criteria

- Exclude expired calls and publications that are not active calls for tenders.
- Exclude calls without a confirmed future response deadline by default.
- Strongly penalize or exclude construction and public works.
- Strongly penalize hardware-only and commodity procurement.
- Strongly penalize catering, cleaning, vehicles, insurance, routine
  maintenance, medical supplies, and unrelated equipment.
- Penalize calls where AI or digital terminology is incidental rather than the
  service being procured.
- Penalize notices with insufficient information to establish a credible fit.
- Penalize opportunities whose requirements clearly describe a delivery scope
  outside EA's consulting and implementation capabilities.

### 6.5 Scoring Algorithm

Calculate four dimension scores, each from 0 to 100:

- `expertise_fit`: strength and diversity of matches with EA capabilities
- `impact_alignment`: apparent alignment with Elements' positive-impact
  orientation, based on the preliminary proxy defined above
- `actionability`: service orientation, available detail, confirmed deadline,
  and apparent suitability for EA
- `urgency`: useful time pressure without rewarding expired or impractically
  close deadlines

Default ranking weights:

- Expertise fit: 45%
- Preliminary impact alignment: 30%
- Actionability: 20%
- Deadline urgency: 5%

The adjusted score is the weighted average of the four dimensions, rounded to
the nearest integer and clamped from 0 to 100. User-adjusted weights must be
normalized to 100% before calculation.

Default score thresholds:

- `75–100`: highly relevant
- `55–74`: worth reviewing
- `<55`: weak match and hidden from the initial view

Additional rules:

- Apply hard eligibility filters before scoring.
- Do not award points merely because a notice contains generic words such as
  “service,” “innovation,” or “digital.”
- Cap repeated matches from the same expertise group so keyword repetition
  cannot dominate the score.
- Reward matches across multiple complementary groups.
- Return structured reasons and penalties, not only a numeric score.
- Deduplicate records using `idweb`, linked notices, and normalized
  buyer/title combinations. Prefer the newest active version.
- Break equal adjusted scores by earliest valid deadline, then newest
  publication date.
- Relevance calculations must be deterministic and independently testable.

Worked examples and their expected dimension scores must be added alongside the
implementation tests.

## 7. Functional Requirements

### 7.1 Opportunity List

The main screen is a dashboard containing a controls area and a result list.
On first load, it requests a candidate set from the backend, applies the default
EA ranking weights, hides weak matches, and orders the remaining calls by
adjusted relevance score.

The header displays:

- Product title and short purpose
- Number of visible calls and total candidates evaluated
- BOAMP retrieval timestamp
- Refresh action

For every result card or row, display:

- Title
- Buyer
- Adjusted relevance score and relevance label
- Compact dimension-score summary
- Two or three strongest selection reasons
- Publication date
- Submission deadline and days remaining
- Location
- Contract type and primary descriptors
- Social or environmental procurement criteria, when supplied by BOAMP
- Short description
- “View details” action

The complete result item must be keyboard accessible. Clicking the item or its
“View details” action opens the detail view. External BOAMP navigation must use
a separate, explicitly labelled link.

### 7.2 Filters and Sorting

Provide the filters defined in User Story 5.3 and the sort modes defined in User
Story 5.5.

Interaction requirements:

- Controls update the visible list immediately without a page reload.
- Text search may be debounced by at most 300 ms.
- Multiple expertise areas may be selected.
- Filter values and result count remain visible while reviewing the list.
- An active-filter summary shows how the list is constrained.
- “Reset filters” clears filters but does not change ranking weights.
- A zero-result state suggests clearing filters rather than reporting a source
  failure.

### 7.3 Ranking Settings

Provide one understandable control for each of the four score dimensions.
Sliders are recommended, but another accessible control is acceptable.

The ranking panel must:

- Display the current relative weight of each dimension.
- Recalculate adjusted scores as controls change.
- Reorder results when adjusted relevance is the active sort mode.
- Preserve the underlying backend dimension scores.
- Prevent an invalid all-zero configuration; if all controls reach zero, restore
  defaults or show a clear validation message.
- Provide concise descriptions of what each dimension means.
- Provide a “Restore EA defaults” action.

No BOAMP request is made when filters, sorting, or ranking settings change.

### 7.4 Opportunity Details

The detail view must satisfy User Story 5.6 and organize information into:

1. Decision summary: adjusted score, relevance label, deadline, and strongest
   reasons.
2. Relevance analysis: all dimension scores, matched signals, penalties,
   concerns, and missing information.
3. Call description: full normalized description and lot details.
4. Procurement information: buyer, procedure, dates, location, contract type,
   CPV codes, descriptors, duration, values, criteria, and funding when
   available.
5. Preliminary impact analysis: impact-alignment score, supporting evidence,
   concerns, confidence, BOAMP procurement criteria, and the statement
   “Estimation préliminaire — non évalué par Elements Impact”.
6. Source actions: BOAMP notice and procurement-document links.

Optional values are omitted or labelled “Non renseigné”; they must never be
rendered as literal `null`, `undefined`, raw JSON, or broken empty sections.

Opening and closing details must preserve the current list position, filters,
sort mode, and ranking settings.

### 7.5 Refresh Behavior

- The initial load may replace the page with a loading state.
- A later refresh keeps current results visible with a non-blocking progress
  indicator.
- Disable repeated refresh clicks while a request is active.
- On success, replace the candidate set, reapply current controls, and update
  the retrieval timestamp.
- On refresh failure, retain the previous results and show a warning.

### 7.6 Interface States

- Initial loading
- Refreshing with previous data visible
- Calls loaded successfully
- No sufficiently relevant calls found
- No calls matching current filters
- BOAMP API error or timeout
- Partial results with an upstream warning

Error messages must identify whether the problem comes from BOAMP or from the
local backend and provide a retry action where useful.

## 8. Technical Architecture

### 8.1 Required Technology Stack

Preserve the initialized monorepo-style layout with independent `backend/` and
`frontend/` applications.

Backend:

- Python 3.12+
- FastAPI
- Uvicorn
- Pydantic models for all public API request and response contracts
- `httpx` for asynchronous BOAMP HTTP requests
- `pytest` for tests
- `respx` or `httpx.MockTransport` for mocked upstream HTTP tests

Frontend:

- React 19
- Vite 8
- JavaScript with JSX, matching the initialized project
- HeroUI v3.2.1
- Tailwind CSS v4
- Native `fetch` or a small isolated API wrapper; do not add Axios solely for
  this POC
- React built-in state and hooks; do not add Redux or another global state
  library

Required frontend packages:

```bash
npm install @heroui/react@3.2.1 @heroui/styles@3.2.1
npm install --save-dev tailwindcss@^4 @tailwindcss/vite@^4
```

HeroUI v3 requires React 19+ and Tailwind CSS v4. Do not use HeroUI v2 packages,
APIs, setup instructions, or examples. Do not substitute another component
library such as Material UI, Ant Design, Chakra UI, Bootstrap, or shadcn/ui.

The main frontend stylesheet must import Tailwind before HeroUI:

```css
@import "tailwindcss";
@import "@heroui/styles";
```

The import order is mandatory.

Add the Tailwind v4 Vite plugin to `vite.config.js` alongside the existing React
plugin:

```js
import tailwindcss from '@tailwindcss/vite'
```

The Vite `plugins` array must contain both `react()` and `tailwindcss()`.

### 8.2 Mandatory HeroUI Documentation Context for the Coding Agent

Before implementing the frontend, the coding agent must load and read the
official HeroUI v3 React LLM documentation. This requirement exists because
HeroUI v3 APIs and composition patterns differ from earlier HeroUI versions.

Required LLM files:

- Full React documentation:
  `https://heroui.com/react/llms-full.txt`
- React component documentation:
  `https://heroui.com/react/llms-components.txt`
- React patterns and recipes:
  `https://heroui.com/react/llms-patterns.txt`

The shorter index is also available at:
`https://heroui.com/react/llms.txt`.

The agent must:

1. Read the full React documentation or, if context is constrained, read both
   the component and patterns files.
2. Use only component names, props, composition patterns, and styling APIs
   documented for HeroUI v3.
3. Consult the component-specific documentation before implementing complex
   components such as Drawer, Modal, Select, Slider, Table, or Toast.
4. Verify the installed version and implementation against the current HeroUI
   v3 documentation if an example conflicts with prior model knowledge.
5. Mention in the delivery notes which HeroUI LLM files were consulted.

Do not copy the remote LLM files into the production bundle. They are
implementation documentation for the coding agent.

### 8.3 Backend Architecture

Use a layered backend with the following responsibilities:

- API layer: FastAPI routes, query validation, response models, and HTTP status
  mapping
- BOAMP client: Opendatasoft query construction, asynchronous HTTP requests,
  bounded pagination, timeout handling, and upstream response validation
- Normalization layer: stable top-level field mapping and defensive extraction
  from `donnees`
- Relevance service: deterministic expertise, impact-alignment, actionability,
  and urgency scoring with structured explanations
- Deduplication service: linked-notice and normalized-title/buyer handling
- Configuration: BOAMP base URL, candidate limit, lookback period, and timeout
  constants

FastAPI route handlers must remain thin. They must not contain BOAMP parsing or
scoring rules.

The backend should retrieve a bounded candidate set rather than the complete
dataset. A reasonable POC target is 100–300 recent candidate notices before
local scoring, with the exact limit defined as a constant.

The backend returns base dimension scores. The frontend calculates the adjusted
weighted score so ranking changes remain instantaneous.

The BOAMP request must have explicit connection and response timeouts. Upstream
errors must be translated into the API statuses defined in Section 10 without
exposing stack traces or raw upstream payloads.

### 8.4 Frontend Architecture

Use a component-oriented React architecture:

- API module isolated from rendering logic
- Dashboard page responsible for data loading and high-level state
- Filter panel responsible only for filter controls
- Ranking panel responsible only for ranking-weight controls
- Opportunity list and opportunity card components
- Opportunity detail drawer or modal
- Reusable score, criterion, metadata, loading, error, and empty-state
  components
- Pure utility functions for filtering, weighted scoring, sorting, date
  formatting, and relevance labels

Use React hooks for server-data state, filters, ranking weights, sorting,
selection, and interface state. Derived results must not be duplicated in state;
calculate them from the candidate set and current controls using pure functions
and `useMemo` where useful.

HeroUI components must provide the accessible interaction foundation. Prefer
HeroUI components over hand-built equivalents for buttons, inputs, search,
selects, sliders, chips, cards, tooltips, progress indicators, skeletons,
drawers/modals, alerts, and empty states.

### 8.5 Data Flow

`BOAMP API → normalization → scoring → backend response → React UI`

Frontend interaction flow:

`candidate set → client filters → adjusted weighted score → sort → rendered list`

Only loading and refreshing call the backend. Filtering, ranking, sorting, and
opening details are client-side operations.

### 8.6 Required File Structure

The exact filenames may vary slightly, but responsibilities must remain
separated. A suitable structure is:

```text
backend/
  src/
    main.py
    api/
      routes.py
    clients/
      boamp.py
    models/
      opportunity.py
    services/
      normalization.py
      relevance.py
      deduplication.py
    config.py
  tests/
    test_api.py
    test_normalization.py
    test_relevance.py

frontend/
  src/
    api/
      opportunities.js
    components/
      FilterPanel.jsx
      RankingPanel.jsx
      OpportunityList.jsx
      OpportunityCard.jsx
      OpportunityDetails.jsx
      ScoreBreakdown.jsx
    utils/
      filtering.js
      ranking.js
      formatting.js
    App.jsx
    index.css
```

Do not implement the complete backend in `main.py` or the complete interface in
`App.jsx`.

## 9. Data Models

### 9.1 Opportunity

The normalized opportunity returned to the frontend contains:

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `id` | string | yes | BOAMP `idweb` |
| `title` | string | yes | Normalized `objet` |
| `description` | string or null | no | Best available full description |
| `buyer` | string | yes | Buyer name, with fallback “Acheteur non renseigné” |
| `publication_date` | ISO date string | yes | BOAMP publication date |
| `submission_deadline` | ISO datetime string | yes | Confirmed future deadline |
| `days_remaining` | integer | yes | Calendar days until deadline, minimum 0 |
| `departments` | string[] | yes | Department codes, possibly empty |
| `location` | string or null | no | Best available place of performance |
| `contract_type` | string or null | no | Services, supplies, or works |
| `procedure_type` | string or null | no | Human-readable procedure |
| `descriptors` | string[] | yes | BOAMP descriptor labels |
| `cpv_codes` | string[] | yes | Extracted CPV codes |
| `procurement_criteria` | string[] | yes | BOAMP `social`, `environmental`, or empty |
| `impact_confidence` | string | yes | `low`, `medium`, or `high` |
| `lots` | OpportunityLot[] | yes | Extracted lots, possibly empty |
| `duration` | string or null | no | Normalized human-readable duration |
| `estimated_value` | string or null | no | Display value when reliably extracted |
| `eu_funded` | boolean or null | no | EU funding status when available |
| `sme_suitable` | boolean or null | no | eForms SME suitability when available |
| `source_url` | URL string | yes | Original BOAMP notice |
| `procurement_document_url` | URL string or null | no | Buyer document or submission URL |
| `score_dimensions` | ScoreDimensions | yes | Four immutable base scores |
| `score_reasons` | ScoreReason[] | yes | Positive structured explanations |
| `score_penalties` | ScoreReason[] | yes | Negative structured explanations |
| `concerns` | string[] | yes | Qualification risks or uncertainty |
| `missing_information` | string[] | yes | Relevant absent fields |

`ScoreDimensions` contains integer values from 0 to 100 for `expertise_fit`,
`impact_alignment`, `actionability`, and `urgency`.

The frontend derives `adjusted_score` and `relevance_level` from
`score_dimensions` and the current ranking weights.

### 9.2 API Response

The response contains:

- `opportunities`: normalized candidate calls
- `candidate_count`: number of BOAMP records evaluated after hard filters
- `returned_count`: number of normalized records returned
- `retrieved_at`: ISO datetime
- `source`: constant value `BOAMP`
- `upstream_warning`: nullable user-safe warning
- `default_ranking_weights`: expertise, impact alignment, actionability, and
  urgency

## 10. API Contract

### `GET /health`

Returns HTTP 200 with:

```json
{
  "status": "ok"
}
```

This endpoint does not call BOAMP.

### `GET /api/opportunities`

Retrieves, normalizes, deduplicates, and scores the current candidate set.

Supported query parameters:

- `published_since`: optional ISO date; defaults to a recent bounded period
- `candidate_limit`: optional integer subject to a safe backend maximum

Frontend filters and ranking weights are intentionally not query parameters:
they apply to the candidate set in the browser.

Responses:

- `200`: successful response, including an empty opportunity list
- `502`: BOAMP returned an invalid response or upstream failure
- `504`: BOAMP timed out
- `422`: invalid query parameters

The endpoint must validate BOAMP data and return only the normalized API model.
It must not expose raw `gestion` or `donnees` payloads.

No refresh endpoint is required. Calling `GET /api/opportunities` again performs
a refresh. Backend caching is optional and must not make the interface appear
fresher than the reported `retrieved_at` timestamp.

## 11. UX and Visual Direction

### 11.1 Product Experience

The interface is a focused decision-support dashboard for EA leadership. It
must feel credible, calm, and information-dense without resembling a raw
administrative database.

The primary UX objective is to answer three questions quickly:

1. Which calls deserve attention?
2. Why are they relevant to EA?
3. What information is needed before deciding whether to investigate further?

Avoid decorative dashboard widgets that do not support these decisions. Do not
use charts merely to fill space.

### 11.2 Page Layout

Desktop layout:

- Sticky or clearly persistent top header containing product identity, result
  count, last retrieval time, and refresh action
- Left control column or top control region containing search, filters, sort,
  and ranking settings
- Main result column containing ranked opportunity cards
- Opportunity details shown in a wide HeroUI Drawer or Modal that leaves the
  user oriented in the result set

Mobile layout:

- Single-column result list
- Filters and ranking controls collapse behind a prominent button and open in a
  Drawer
- Cards retain score, buyer, deadline, primary reasons, and details action
- No horizontal scrolling for primary content

The layout should remain usable at approximately 360 px, 768 px, and 1280 px
viewport widths.

### 11.3 Visual Hierarchy

Each opportunity card must prioritize:

1. Adjusted relevance score and label
2. Call title
3. Buyer and response deadline
4. Strongest relevance reasons
5. Contract metadata and procurement criteria

Use progressive disclosure. The list provides decision-making summaries; the
detail view contains full descriptions, all score evidence, lots, and extended
procurement metadata.

The relevance score must be visually prominent but must not dominate the title
or imply certainty. Always pair it with a text label and reasons.

### 11.4 HeroUI Component Requirements

Use HeroUI v3 components where appropriate:

- `Button` for refresh, reset, details, and source actions
- `SearchField` or documented search/input composition for free-text search
- `Select`, `ComboBox`, `CheckboxGroup`, or `TagGroup` for filters
- `Slider` for ranking weights
- `Chip`, `Tag`, or `Badge` for relevance labels, expertise matches, and
  procurement criteria
- `Card` or `Surface` for opportunity summaries
- `Drawer` or `Modal` for opportunity details and mobile controls
- `Tooltip` or `Description` for short explanations of score dimensions
- `Skeleton`, `Spinner`, or `ProgressBar` for loading and refresh feedback
- `Alert`, `Toast`, and `EmptyState` for warnings, failures, and empty results

These names are indicative of HeroUI v3 capabilities. The implementation must
confirm exact exports and composition using the HeroUI LLM documentation before
coding.

Do not recreate a HeroUI component with custom clickable `<div>` elements.
Custom CSS is appropriate for layout and product-specific score presentation,
not for replacing accessible library primitives.

### 11.5 Theme and Styling

- Use HeroUI semantic theme tokens rather than hard-coded component colors.
- Use `background`, `surface`, `foreground`, `muted`, `accent`, `success`,
  `warning`, `danger`, `separator`, and related semantic roles according to the
  official HeroUI v3 documentation.
- Define a small EA-oriented theme through CSS variables. Prefer a restrained
  neutral foundation with one distinctive accent color.
- Use success colors for confirmed positive states, warning colors for
  uncertainty or approaching deadlines, and danger colors only for errors or
  genuinely critical states.
- Do not communicate score level or impact confidence by color alone.
- Keep border radius, spacing, typography, and elevation consistent across
  cards and panels.
- Light mode is required. Dark mode is optional and must not delay core
  functionality.

### 11.6 Interaction Requirements

- All controls must have visible labels or accessible names.
- Interactive elements must show hover, focus, pressed, disabled, and loading
  states where applicable.
- Keyboard users must be able to search, filter, adjust ranking, open details,
  close overlays, and activate external links.
- Opening an overlay must move focus into it; closing it must restore focus to
  the triggering result.
- Ranking changes should feel immediate. Avoid blocking spinners for local
  recalculation.
- Use subtle motion only where it clarifies state changes. Respect
  `prefers-reduced-motion`.
- Confirm potentially confusing actions through inline feedback, not unnecessary
  confirmation dialogs.

### 11.7 Content and Language

- All user-facing text is in French.
- Use concise, plain-language labels suitable for leadership users rather than
  procurement or data-engineering jargon.
- Dates use French formatting and explicitly show the year.
- Deadlines show both the date and a relative label such as “12 jours restants”.
- Preliminary impact analysis always includes the disclaimer “Estimation
  préliminaire — non évalué par Elements Impact”.
- Unknown values use “Non renseigné” or a more specific explanation.

### 11.8 Accessibility

Target WCAG 2.1 AA for the POC:

- Sufficient text and control contrast
- Visible keyboard focus
- Semantic headings and landmarks
- Proper form labels and validation messages
- No color-only meaning
- Accessible overlay behavior
- Touch targets large enough for mobile use
- Status and error changes announced appropriately to assistive technologies

## 12. Non-Functional Requirements

- BOAMP request timeout
- Stable behavior with missing fields
- No secrets required
- Useful backend logging
- Basic accessibility
- Reasonable performance for the selected result limit

## 13. Acceptance Criteria

### Retrieval and Initial Ranking

- Given BOAMP returns active service calls and irrelevant notices, when the
  dashboard loads, then only normalized active candidates are returned and the
  initial view prioritizes strong EA matches.
- Given an award notice, expired call, or call without a deadline, when hard
  filters run, then it is excluded from the default candidate set.

### Filtering

- Given a loaded list, when the user changes any filter, then visible results
  and their count update without a BOAMP request.
- Given filters produce no matches, then the interface shows a filter-specific
  empty state and allows all filters to be reset.

### Adjustable Ranking

- Given loaded opportunities, when the user changes ranking weights, then
  adjusted scores and ordering update immediately without a backend request.
- Given ranking controls have changed, when the user restores defaults, then
  default weights and default adjusted ordering return.
- Given two calls have equal adjusted scores, then the call with the earlier
  valid deadline appears first.

### Explainability

- Given an opportunity has positive and negative signals, then its detail view
  shows dimension scores, matched reasons, penalties, concerns, and missing
  information.
- Score explanations correspond to deterministic rules and can be reproduced by
  unit tests.

### Details and Source Navigation

- Given a result is opened, then all available normalized details are displayed
  without raw JSON or literal null values.
- Given a result contains BOAMP social or environmental criteria, then they are
  labelled as procurement criteria and may contribute only as supporting
  evidence to the preliminary impact-alignment score.
- Given any result is opened, then its preliminary impact score, evidence,
  confidence, and concerns are shown with the disclaimer “Estimation
  préliminaire — non évalué par Elements Impact”.
- Given a notice has no credible impact evidence, then it receives a neutral or
  low-confidence impact-alignment result rather than being labelled negatively
  impactful.
- Closing the detail view preserves filters, ranking settings, sort mode, and
  list position.
- BOAMP and procurement-document links open the correct external source in a new
  tab.

### Resilience

- Given BOAMP times out on initial load, then the user sees a clear retryable
  upstream error.
- Given a refresh fails after a successful load, then previous results remain
  visible with a warning.
- Given one BOAMP record is malformed, then valid records still load and the API
  may report a partial-data warning.
- Given optional nested eForms or legacy fields are absent, then normalization
  succeeds with nullable or empty values.

### Build and Run

- The backend starts with the documented command and `/health` returns 200.
- Backend tests pass without making live BOAMP requests.
- The frontend lint and production build commands pass.
- The frontend uses HeroUI v3.2.1, Tailwind CSS v4, and the Tailwind Vite plugin;
  no HeroUI v2 package or API is present.
- The frontend stylesheet imports `tailwindcss` before `@heroui/styles`.
- The delivery notes identify the HeroUI LLM documentation files consulted by
  the coding agent.
- The dashboard is usable with keyboard-only navigation and at mobile, tablet,
  and desktop viewport widths.
- Filters, ranking controls, loading states, empty states, errors, and
  opportunity details use accessible HeroUI primitives where suitable.
- The complete application can be run locally using only the documented
  installation and startup commands.

## 14. Testing Expectations

- Unit tests for scoring and normalization
- Backend endpoint tests with mocked BOAMP responses
- Unit tests for frontend filtering and weighted-ranking utilities
- At least one frontend interaction test covering filter or ranking changes and
  opening an opportunity detail view
- Manual keyboard and responsive-layout checks
- Frontend build and lint checks
- Manual demo checklist

## 15. Delivery Instructions

- Preserve the supplied stack
- Document commands to install and run both applications
- Do not require external credentials
- Update the README if needed
- Keep the implementation focused on the POC
- Record the installed HeroUI and Tailwind versions and the consulted HeroUI LLM
  documentation URLs in the README or delivery notes

## 16. Decisions and Future Improvements

- Rationale for deterministic scoring in the POC
- Potential semantic or LLM-based ranking
- Persistence
- Alerts
- User feedback loops
- Configurable relevance criteria
- Integration with Elements Impact for a separate SWB-based impact assessment
