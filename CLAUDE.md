# Context Engineering Development Guidelines

These guidelines ensure AI assistants have comprehensive context for successful feature implementation.

## Philosophy

### Core Principles

- **Context over Cleverness** - Comprehensive context beats clever prompts
- **Patterns over Instructions** - Show examples rather than explain
- **Validation over Hope** - Every implementation must pass defined gates
- **Iteration over Perfection** - Build incrementally with continuous validation

### Context Engineering Mindset

- Every feature needs a complete implementation blueprint (PRP)
- Examples guide implementation better than documentation
- Validation gates ensure quality without human review
- Error patterns help AI self-correct

## Project Structure

### Required Files and Folders

```
project/
├── .claude/
│   ├── commands/          # Custom slash commands
│   └── settings.local.json # Permissions configuration
├── PRPs/
│   ├── templates/         # PRP templates
│   └── *.md              # Generated PRPs
├── examples/             # Code patterns and examples
├── CLAUDE.md            # This file - project rules
├── INITIAL.md           # Feature request template
└── README.md            # Project documentation
```

### File Conventions

- **PRPs**: Product Requirements Prompts - comprehensive implementation blueprints
- **INITIAL.md**: Template for describing new features
- **examples/**: Reference implementations showing patterns to follow

## Development Process

### 1. Feature Request (INITIAL.md)

Describe what you want to build:

```markdown
## FEATURE:
[Specific functionality and requirements]

## EXAMPLES:
[Reference files in examples/ folder]

## DOCUMENTATION:
[Links to relevant APIs, libraries, docs]

## OTHER CONSIDERATIONS:
[Gotchas, constraints, performance requirements]
```

### 2. Generate PRP

```bash
/generate-prp INITIAL.md
```

This creates a comprehensive implementation blueprint including:
- Complete context from codebase research
- Step-by-step implementation plan
- Validation gates that must pass
- Error handling patterns
- Success criteria

### 3. Execute Implementation

```bash
/execute-prp PRPs/your-feature.md
```

AI assistant will:
- Load complete PRP context
- Create detailed implementation plan
- Execute each step with validation
- Fix issues until all gates pass

## Code Quality Standards

### Implementation Requirements

- **Follow Existing Patterns**: Mimic code structure from examples/
- **Comprehensive Testing**: Include unit tests for all functionality
- **Error Handling**: Handle edge cases and failure scenarios
- **Documentation**: Update relevant docs and docstrings
- **Validation Gates**: All specified commands must pass

### Validation Gates

Every PRP must include executable validation commands:

```bash
# Example validation gates
npm run lint
npm run test
npm run build
pytest tests/ -v
ruff check --fix
mypy .
```

### Success Criteria

- All validation gates pass
- Implementation matches PRP requirements
- Code follows project conventions
- Tests achieve required coverage
- Documentation is updated

## Context Engineering Best Practices

### Writing Effective PRPs

1. **Complete Context**: Include all necessary information
2. **Specific Examples**: Reference actual code patterns
3. **Clear Validation**: Define executable success criteria
4. **Error Patterns**: Document common failure modes
5. **Implementation Path**: Provide step-by-step guidance

### Using Examples Effectively

Place reference implementations in `examples/`:

- **Code Structure**: How to organize modules
- **Testing Patterns**: Test file structure and assertions
- **Integration Patterns**: API clients, database connections
- **CLI Patterns**: Argument parsing, output formatting
- **Error Handling**: Exception handling and recovery

### Documentation Standards

- **API References**: Include specific documentation URLs
- **Library Guides**: Link to relevant sections
- **Implementation Examples**: Reference working code
- **Gotchas**: Document common pitfalls and solutions

## AI Assistant Behavior

### Required Actions

- **Always use TodoWrite**: Track implementation progress
- **Follow PRP exactly**: Implement all specified requirements
- **Run validation gates**: Ensure all checks pass before completion
- **Fix failures iteratively**: Use error context to resolve issues
- **Reference examples**: Follow established patterns

### Validation Loop

1. Implement component
2. Run validation gates
3. If failures occur:
   - Analyze specific errors
   - Apply fixes based on PRP guidance
   - Re-run validations
4. Repeat until all gates pass
5. Mark component complete

### Error Handling

- **Use PRP Context**: Reference error patterns in PRP
- **Incremental Fixes**: Address one issue at a time
- **Re-validate**: Run gates after each fix
- **Document Issues**: Update PRP if new patterns emerge

## Quality Assurance

### Definition of Done

- [ ] All PRP requirements implemented
- [ ] All validation gates pass
- [ ] Code follows project patterns
- [ ] Tests provide adequate coverage
- [ ] Documentation is updated
- [ ] Error handling is comprehensive

### PRP Quality Score

Rate each PRP 1-10 based on:
- Completeness of context
- Clarity of implementation path
- Executable validation gates
- Error handling guidance
- Reference examples quality

Aim for 8+ to ensure one-pass implementation success.

## Integration Notes

### Existing Codebase

- Study similar implementations before starting
- Use existing utilities and helper functions
- Follow established naming conventions
- Match existing test patterns

### External Dependencies

- Check if libraries are already used in project
- Prefer project's existing toolchain
- Document any new dependencies in PRP
- Include installation/setup instructions

## Success Metrics

### Implementation Success

- **One-pass completion**: Feature works on first execution
- **All gates pass**: No manual fixes required
- **Pattern consistency**: Matches existing code style
- **Comprehensive testing**: Edge cases are covered

### Process Success

- **Context completeness**: All needed info in PRP
- **Implementation efficiency**: Minimal back-and-forth
- **Quality maintenance**: No regression in existing features
- **Documentation accuracy**: Updated docs reflect changes

Remember: The goal is to provide AI assistants with enough context to successfully implement features without additional guidance or iteration.