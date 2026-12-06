# AGENTS.md — Pakistan New Car Prices Data System

## 1. PROJECT IDENTITY

Project: Pakistan New Car Prices Data System

Source website:
https://www.pricedata.pk/automotive/car-prices-in-pakistan

Project objective:
Build a reliable automated web scraping and REST API system that extracts ONLY the "New Car Prices in Pakistan 2026" table, stores its data in MongoDB Atlas, and exposes it through FastAPI.

The system must update its source data automatically every 24 hours using GitHub Actions.

## 2. STRICT PROJECT SCOPE

IMPORTANT: The source website contains multiple sections and other automotive information.

Scrape ONLY:

"New Car Prices in Pakistan 2026"

Required fields:
- Brand
- Model
- Engine
- Transmission
- Price
- Segment

Do NOT scrape:
- Used Car Prices Guide
- Car Financing & Loans
- Why Car Prices Are Rising
- Best Value Cars
- FAQs
- Other website sections
- Other automotive categories
- News or unrelated articles

Do not expand the scope without explicit approval.

If the source table changes, report the change before modifying the data model.

## 3. TECHNOLOGY STACK

- Python
- Requests
- BeautifulSoup
- Pandas (only if useful)
- Playwright (only if JavaScript rendering is necessary)
- FastAPI
- Pydantic
- MongoDB Atlas
- PyMongo
- GitHub Actions
- Vercel (if compatible with the selected Python deployment configuration)
- Pytest

Avoid unnecessary libraries and infrastructure.

## 4. ENGINEERING PRINCIPLES

Follow these principles throughout development:

### Architecture
- Separation of concerns.
- Modular architecture.
- Single responsibility principle.
- DRY (Don't Repeat Yourself).
- KISS (Keep It Simple).
- SOLID principles where appropriate.
- Dependency injection where useful.
- Reusable services and utilities.

### Code Quality
- Use meaningful names.
- Use Python type hints.
- Follow PEP 8.
- Use clear function and class responsibilities.
- Avoid oversized files and functions.
- Avoid duplicated business logic.
- Document complex logic.
- Never use unnecessary abstractions.

### Error Handling
- Handle network failures.
- Set request timeouts.
- Implement controlled retries.
- Handle missing HTML elements.
- Validate extracted data.
- Handle MongoDB failures.
- Return meaningful API errors.
- Log errors with useful context.
- Never silently ignore failures.

### Data Integrity
- Normalize extracted prices into numeric PKR values.
- Preserve original displayed price where useful.
- Prevent duplicate records.
- Use stable identifiers.
- Use MongoDB upserts.
- Never overwrite valid records with incomplete scraping results.
- Track scraping timestamps.
- Record historical prices only when the price changes.
- Do not invent missing values.

### Security
- Never hardcode credentials.
- Use environment variables.
- Maintain `.env.example`.
- Add `.env` to `.gitignore`.
- Use GitHub repository secrets.
- Restrict database credentials to necessary permissions.
- Never expose secrets in API responses or logs.
- Respect source website restrictions.
- Never bypass CAPTCHA, authentication or access controls.

### Performance
- Scrape once every 24 hours.
- Do not scrape on every API request.
- Use MongoDB as the source for API responses.
- Implement appropriate database indexes.
- Avoid unnecessary database queries.
- Use pagination for large API responses.
- Keep the API independent from the scraper's execution.

## 5. SCRAPING RULES

- Inspect the actual HTML before writing selectors.
- Target the exact New Car Prices table.
- Never rely on guessed CSS selectors.
- Handle table header changes.
- Handle whitespace and currency formatting.
- Detect empty or unexpected responses.
- Validate records before saving.
- Track the source URL and scrape timestamp.
- Do not treat a successful HTTP response as proof of successful extraction.

If the table cannot be extracted, investigate the actual rendering mechanism before choosing another scraping technique.

## 6. DATABASE RULES

Use MongoDB Atlas.

Separate database access logic from scraping and API routes.

Recommended collections:
- cars
- price_history

Requirements:
- Stable unique car identifier.
- Appropriate indexes.
- Upsert operations.
- Duplicate prevention.
- Price change detection.
- Historical price tracking.
- Safe database updates.

Use a controlled update process so a failed or incomplete scraping run cannot erase valid data.

## 7. AUTOMATION RULES

GitHub Actions must:
- Execute daily using UTC cron.
- Support manual execution.
- Install dependencies.
- Load secrets securely.
- Execute the scraper.
- Report success or failure.
- Avoid concurrent overlapping runs.

The workflow must not expose database credentials.

## 8. API RULES

Use FastAPI and Pydantic.

API requirements:
- Consistent JSON response format.
- Proper HTTP status codes.
- Input validation.
- Pagination.
- Search and filtering.
- Error handling.
- CORS restrictions.
- Health endpoint.
- Database connectivity checks.

The API must read stored data rather than scraping the website directly.

## 9. TESTING RULES

Use Pytest.

Write tests for:
- HTML parsing.
- Data normalization.
- Missing fields.
- Duplicate detection.
- Price validation.
- Database upserts.
- Price history.
- API endpoints.
- Error handling.

Use mocked HTTP responses and test database fixtures where appropriate.

Never depend on a live third-party website for every automated unit test.

## 10. DEVELOPMENT WORKFLOW

Always follow this sequence:

1. Inspect existing repository.
2. Understand current architecture.
3. Identify potential risks.
4. Create implementation plan.
5. Implement only the approved phase.
6. Run tests.
7. Verify actual results.
8. Review code quality and security.
9. Update documentation.
10. Report completion and unresolved issues.

Do not implement all phases simultaneously.

Do not overwrite working files unnecessarily.

Do not invent test results or claim unverified deployment success.

## 11. COMMUNICATION RULES

At the end of each phase, provide:

- What was implemented.
- Files created or modified.
- Tests performed.
- Actual test results.
- Problems encountered.
- Remaining tasks.
- Any credentials or actions required from me.

Wait for explicit approval before proceeding to the next phase.

## 12. FINAL OBJECTIVE

The final architecture must work as follows:

PriceData.pk
    ↓
Python Scraper
    ↓
Data Validation
    ↓
MongoDB Atlas
    ↓
FastAPI
    ↓
React/Vite Frontend

GitHub Actions triggers the scraper every 24 hours.

The API serves the latest successfully stored data.

Maintainability, correctness, security, reliability and data integrity take priority over implementation speed.
