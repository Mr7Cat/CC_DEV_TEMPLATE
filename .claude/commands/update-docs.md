# Update Documentation

## Arguments: $ARGUMENTS (optional: specific docs to update or "all")

**Purpose**: Systematically update project documentation to reflect code changes, new features, API modifications, and database schema updates. Ensures documentation stays synchronized with codebase according to project development guidelines.

## When to Use Update Docs

### Automatic Triggers (Required by CLAUDE.md):
- After API endpoint changes or additions
- Database schema modifications (new fields, tables, constraints)
- New feature implementations
- Bug fixes that affect user-facing functionality
- Configuration or environment changes

### Manual Triggers:
- Regular documentation maintenance
- Before releases or deployments
- After significant refactoring
- When documentation drift is detected

## Documentation Update Strategy

### 1. **Analysis Phase**
   - Scan for recent code changes affecting documented features
   - Identify documentation files that need updates
   - Check for new features requiring documentation
   - Review API changes and database migrations

### 2. **Systematic Update Process**
   ```
   docs/README_BILLING.md     → Core system functionality
   docs/database_schema.md    → Database structure and changes
   docs/database_erd.md       → Entity relationship updates
   README.md                  → Project overview and setup
   api/ comments              → Inline API documentation
   tests/README*.md           → Testing procedures
   ```

### 3. **Content Validation**
   - Verify all code examples are current and working
   - Update API endpoint documentation with correct parameters
   - Ensure database schema reflects current migrations
   - Check that screenshots and diagrams are up-to-date
   - Validate all links and references

## Implementation Workflow

### Phase 1: Change Detection (2-3 minutes)
- **Recent Commits**: Analyze git log for documentation-affecting changes
- **File Analysis**: Check modified files for API/schema changes
- **Feature Mapping**: Identify which docs need updates
- **Priority Assessment**: Critical updates first (API, schema, breaking changes)

### Phase 2: Content Updates (10-20 minutes)
- **API Documentation**: Update endpoint signatures, parameters, examples
- **Database Docs**: Add new fields, update constraints, refresh examples
- **Feature Docs**: Document new functionality with usage examples
- **Configuration**: Update setup instructions and environment variables

### Phase 3: Validation & Testing (5-10 minutes)
- **Link Checking**: Verify all internal and external links work
- **Code Examples**: Test that documented code snippets execute correctly
- **Schema Validation**: Ensure database examples match current structure
- **Consistency Check**: Verify documentation follows project style guidelines

## Document-Specific Update Rules

### README_BILLING.md Updates
```bash
# Check for:
- New API endpoints in api/billing.py
- Database schema changes in models/billing.py
- New payment methods or business logic
- WebSocket event changes
- New configuration options
```

### database_schema.md Updates
```bash
# Check for:
- New tables or columns in models/*.py
- Index changes or constraints
- Enum updates or new types
- Migration files in init-scripts/
- Foreign key relationship changes
```

### API Documentation Updates
```bash
# Check for:
- New routes in api/*.py files
- Parameter changes in Pydantic models
- Response format modifications
- Authentication requirement changes
- Error code updates
```

## Automation Helpers

### Git-Based Change Detection
```bash
# Find recent API changes
git log --since="1 week ago" --name-only | grep -E "(api/|models/)" 

# Find database-related changes
git log --since="1 week ago" --name-only | grep -E "(models/|init-scripts/|*migration*)"

# Find configuration changes
git log --since="1 week ago" --name-only | grep -E "(\.env|requirements|config|settings)"
```

### Documentation Quality Checks
```bash
# Validate markdown syntax
markdownlint docs/**/*.md

# Check for broken links (if available)
markdown-link-check docs/**/*.md

# Verify code examples (project-specific)
python -m doctest docs/examples/*.py
```

## Context-Aware Updates

### Smart Documentation Generation
1. **Follow Existing Patterns**: Maintain consistent format and style
2. **Preserve User Customizations**: Don't overwrite manual additions
3. **Generate Examples**: Create realistic, working code examples
4. **Update Cross-References**: Fix internal links and references

### Content Guidelines
- **API Examples**: Use realistic data and proper authentication
- **Database Examples**: Show actual table structures and relationships
- **Code Snippets**: Ensure they work with current codebase
- **Troubleshooting**: Update common issues and solutions

## Project-Specific Requirements

### Gaming Center Billing System Context
```bash
# Key documentation areas:
- Real-time billing API changes
- WebSocket event updates
- Payment method modifications
- Device management features
- User authentication changes
- Database migration documentation
```

### Validation Commands
```bash
# Code validation (from CLAUDE.md requirements)
ruff check --fix
mypy . --ignore-missing-imports
pytest tests/unit/ -v

# Documentation tests
python tests/test_documentation_examples.py

# API documentation validation
python tests/test_api_integration.py --docs-mode
```

## Update Triggers and Automation

### Pre-Commit Hook Integration
```bash
# Add to .git/hooks/pre-commit
if git diff --cached --name-only | grep -E "(api/|models/|init-scripts/)"; then
    echo "⚠️  Code changes detected that may require documentation updates"
    echo "💡 Consider running: /update-docs"
fi
```

### CI/CD Integration
```bash
# GitHub Actions or similar
- name: Check Documentation Freshness
  run: |
    ./scripts/check_docs_freshness.sh
    if [ $? -ne 0 ]; then
      echo "📝 Documentation appears outdated"
      exit 1
    fi
```

## Success Criteria

### Completeness Checklist
- [ ] All API changes documented with examples
- [ ] Database schema reflects current structure
- [ ] New features have usage documentation
- [ ] Breaking changes are clearly marked
- [ ] All code examples execute successfully
- [ ] Links and cross-references work
- [ ] Documentation follows project style guide

### Quality Metrics
- **Accuracy**: All examples work with current codebase
- **Completeness**: No missing documentation for new features
- **Consistency**: Follows established documentation patterns
- **Usability**: New developers can follow setup and usage instructions

## Error Handling and Recovery

### Common Documentation Issues
1. **Outdated Examples**: Code examples that don't work with current API
2. **Missing Dependencies**: Setup instructions missing required packages
3. **Broken Links**: Internal references to moved or deleted content
4. **Schema Drift**: Database documentation not matching current structure

### Recovery Strategies
1. **Validation-First**: Always test examples before documenting
2. **Version Tracking**: Note which version documentation applies to
3. **Modular Updates**: Update sections independently to minimize errors
4. **Rollback Plan**: Keep backup of working documentation versions

## Advanced Features

### Smart Documentation Generation
```bash
# Auto-generate API docs from OpenAPI spec
python scripts/generate_api_docs.py > docs/api_reference.md

# Extract database schema documentation
python scripts/extract_schema_docs.py > docs/schema_reference.md

# Generate changelog from git commits
python scripts/generate_changelog.py > docs/CHANGELOG.md
```

### Integration with Development Workflow
- **TodoWrite Integration**: Track documentation tasks alongside code changes
- **Test Integration**: Ensure documented examples are tested
- **Review Process**: Include documentation review in code review process

## Usage Examples

### Update All Documentation
```bash
/update-docs all
```

### Update Specific Documentation Areas
```bash
/update-docs api billing
/update-docs database schema
/update-docs readme setup
```

### Quick Documentation Sync
```bash
/update-docs --quick
# Updates only critical user-facing documentation
```

Remember: Good documentation is code that teaches. Keep it accurate, useful, and synchronized with the living codebase.