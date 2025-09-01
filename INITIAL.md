# Feature Request Template

Use this template to describe new features for Context Engineering implementation.

## FEATURE:
[Describe what you want to build. Be specific about:
- Functionality and user experience
- Technical requirements and constraints
- Performance expectations
- Integration points with existing systems]

Example:
"Build an async web scraper using BeautifulSoup that extracts product data from e-commerce sites, handles rate limiting with exponential backoff, stores results in PostgreSQL with proper indexing, and provides a REST API for querying scraped data."

## EXAMPLES:
[List files in the examples/ folder that show relevant patterns. Explain:
- Which patterns should be followed
- What aspects are most important to mimic
- Any variations needed for your specific use case]

Example:
- `examples/api_client.py`: Follow the retry logic and error handling patterns
- `examples/database_models.py`: Use similar table structure and relationships
- `examples/tests/test_scraper.py`: Copy the async testing approach

## DOCUMENTATION:
[Include links to relevant documentation with specific sections:
- API documentation
- Library guides
- Architecture documents
- Database schemas
- External service documentation]

Example:
- BeautifulSoup Documentation: https://beautiful-soup-4.readthedocs.io/en/latest/
- PostgreSQL Async Driver: https://magicstack.github.io/asyncpg/current/
- Rate Limiting Best Practices: https://cloud.google.com/apis/design/design_patterns#rate_limiting

## OTHER CONSIDERATIONS:
[Mention important details that AI assistants commonly miss:
- Authentication requirements
- Rate limits or quotas
- Common pitfalls and gotchas
- Performance requirements
- Security considerations
- Deployment constraints
- Testing requirements]

Example:
- Many e-commerce sites block requests without proper User-Agent headers
- Respect robots.txt and implement polite crawling delays
- Handle JavaScript-rendered content with Playwright if needed
- Implement proper connection pooling for database operations
- Add comprehensive logging for debugging failed scrapes
- Consider GDPR compliance for data storage