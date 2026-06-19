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
work with organizations whose activities benefit society. Consequently, an
opportunity is valuable not only when it matches EA's technical and consulting
expertise, but also when the buyer or project demonstrates a credible positive
social or environmental impact.

The application must:

- Retrieve recent public procurement notices from BOAMP.
- Evaluate each notice against explicit business, technical, and impact-related
  relevance criteria.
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
is relevant to EA's expertise and impact values, and identify credible
opportunities worth investigating further. Success is based primarily on the
quality and explainability of the selected opportunities, not on the number of
notices returned.

## 2. Business Context

- Primary users: EA leadership and business development team
- Typical workflow
- What makes an opportunity relevant to EA
- EA's areas of expertise:
  - AI and agentic systems
  - Digital sovereignty
  - Responsible digital transformation
  - Human support and AI adoption
  - Positive-impact technology

## 3. Scope

### 3.1 In Scope

- Retrieve recent BOAMP notices
- Normalize useful notice fields
- Score their relevance
- Display ranked opportunities
- Filter and inspect results
- Explain each relevance score

### 3.2 Out of Scope

- Authentication
- Automated tender applications
- Notifications
- Persistent user accounts
- Production deployment
- LLM-based analysis
- Exhaustive BOAMP coverage

## 4. Assumptions and Constraints

- Public BOAMP API without authentication
- Existing Python/FastAPI and React/Vite projects
- Local execution
- French-language interface
- Stateless POC
- Graceful behavior when BOAMP is unavailable

## 5. User Stories

- View recent relevant opportunities
- Understand why an opportunity is relevant
- Sort opportunities by score or deadline
- Filter by minimum score, category, or keyword
- Open the original BOAMP notice
- Refresh data
- Distinguish loading, empty, and error states

## 6. Relevance Model

### 6.1 Input Fields

- Title
- Description or object
- Buyer
- CPV codes or categories
- Publication date
- Submission deadline
- Location
- Procedure type

### 6.2 Positive Criteria

Define explicit keywords, categories, and weights for:

- Artificial intelligence
- Data and software
- Digital transformation
- Digital sovereignty and cybersecurity
- Consulting and change management
- Sustainability and positive impact

### 6.3 Negative Criteria

- Construction and public works
- Commodity procurement
- Catering, cleaning, vehicles, medical supplies, and similar categories
- Expired deadlines
- Missing or unusable descriptions

### 6.4 Scoring Algorithm

- Deterministic weighted score from 0 to 100
- Case- and accent-insensitive matching
- Score thresholds:
  - `75–100`: highly relevant
  - `50–74`: potentially relevant
  - `<50`: low relevance
- Score explanation containing matched criteria
- Deduplication and tie-breaking rules
- Worked examples with expected scores

## 7. Functional Requirements

### 7.1 Opportunity List

For every result, display:

- Title
- Buyer
- Relevance score and label
- Matched criteria
- Publication date
- Submission deadline
- Location
- Short description
- BOAMP source link

### 7.2 Filters and Sorting

- Minimum relevance
- Text search
- Relevance category
- Sort by score, publication date, or deadline
- Reset filters

### 7.3 Opportunity Details

- Full available description
- Procurement metadata
- Score breakdown
- Link to original notice

### 7.4 Interface States

- Initial loading
- Refreshing
- No results
- API error
- Partial or malformed data

## 8. Technical Architecture

### 8.1 Backend

- FastAPI
- BOAMP API client
- Normalization layer
- Relevance scoring service
- REST endpoints
- Timeout and error handling

### 8.2 Frontend

- React
- API client
- Page and component breakdown
- Client-side interaction state
- Responsive layout

### 8.3 Data Flow

`BOAMP API → normalization → scoring → backend response → React UI`

### 8.4 Suggested File Structure

Specify the expected backend and frontend modules so the implementation does
not place all responsibilities in a single file.

## 9. Data Models

### 9.1 Opportunity

Define types and nullability for:

- `id`
- `title`
- `description`
- `buyer`
- `publication_date`
- `submission_deadline`
- `location`
- `procedure_type`
- `cpv_codes`
- `source_url`
- `relevance_score`
- `relevance_level`
- `matched_criteria`

### 9.2 API Response

- Results
- Result count
- Retrieval timestamp
- Optional upstream warning

## 10. API Contract

For each endpoint, define:

- Method and path
- Query parameters
- Response schema
- Status codes
- Example response

Suggested endpoints:

- `GET /health`
- `GET /api/opportunities`
- `POST /api/opportunities/refresh`, only if caching is implemented

## 11. UX and Visual Direction

- Professional, readable dashboard
- Visually prominent relevance score
- Clear hierarchy and accessible colors
- Desktop-first but usable on mobile
- No unnecessary design-system dependency

## 12. Non-Functional Requirements

- BOAMP request timeout
- Stable behavior with missing fields
- No secrets required
- Useful backend logging
- Basic accessibility
- Reasonable performance for the selected result limit

## 13. Acceptance Criteria

Define verifiable Given/When/Then scenarios for:

- Successful retrieval and ranking
- Correct score explanations
- Filtering and sorting
- Source links
- Empty BOAMP response
- BOAMP outage
- Missing fields
- Frontend build and backend startup

## 14. Testing Expectations

- Unit tests for scoring and normalization
- Backend endpoint tests with mocked BOAMP responses
- Frontend build and lint checks
- Manual demo checklist

## 15. Delivery Instructions

- Preserve the supplied stack
- Document commands to install and run both applications
- Do not require external credentials
- Update the README if needed
- Keep the implementation focused on the POC

## 16. Decisions and Future Improvements

- Rationale for deterministic scoring in the POC
- Potential semantic or LLM-based ranking
- Persistence
- Alerts
- User feedback loops
- Configurable relevance criteria
