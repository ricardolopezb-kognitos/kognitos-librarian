# BDK Expert System Usage Guide

This directory contains comprehensive BDK documentation to make any developer expert-level at building books. Here's how to use these resources effectively with Claude Code.

## 📁 Files Overview

### `/tmp/BDK_Expert_Guide.md` - The Complete Reference
- **What it is:** Comprehensive 800+ line guide covering the entire BDK ecosystem
- **When to use:** Deep understanding, troubleshooting, advanced patterns, architecture questions
- **Best for:** Initial learning, debugging complex issues, implementing advanced features

### `/tmp/CLAUDE_BDK_CONTEXT.md` - Quick Developer Reference  
- **What it is:** Streamlined practical guide optimized for active development
- **When to use:** Day-to-day book development, quick templates, common patterns
- **Best for:** Building books efficiently, avoiding common mistakes, following best practices

## 🚀 Quick Start Workflow

### 1. First Time Setup
```bash
# In your BDK workspace, reference both files:
cat /tmp/BDK_Expert_Guide.md
cat /tmp/CLAUDE_BDK_CONTEXT.md
```

### 2. Starting a New Book Project
```
Reference /tmp/CLAUDE_BDK_CONTEXT.md and examine book-[similar_service] to understand patterns, then create a new book for [your_service] that can [list_capabilities].

Follow these steps:
1. First examine existing books similar to my target integration
2. Set up the project structure following BDK conventions  
3. Implement the @book decorator with proper metadata
4. Add connection methods using @connect
5. Build procedures with @procedure one by one
6. Test with bdk-lint after each major component
```

### 3. For Complex Integration Challenges
```
Using the patterns from /tmp/BDK_Expert_Guide.md, help me implement [specific_feature] for my book. I need to understand [specific_topic] and follow the established patterns from similar books.

Key areas to reference:
- Blueprint implementation (if applicable)
- Filter expression handling
- Discovery patterns for dynamic capabilities
- OAuth implementation
- Error handling best practices
```

## 🎯 Optimal Prompting Strategies

### Pattern 1: New Book Development
```
I need to create a BDK book for [SERVICE_NAME] that integrates with [API_TYPE].

Reference: /tmp/CLAUDE_BDK_CONTEXT.md for development patterns

Requirements:
- Service provides [list key capabilities]
- Authentication via [auth_method]  
- Need to support [specific operations]

Steps:
1. Examine book-[most_similar] for patterns
2. Set up project structure
3. Implement core book class with decorators
4. Add authentication methods
5. Build procedures following natural language examples
6. Test and validate with linter

Focus on following BDK conventions and avoiding common mistakes listed in the guide.
```

### Pattern 2: Debugging/Troubleshooting
```
I'm having issues with my BDK book. Reference /tmp/BDK_Expert_Guide.md debugging section.

Problem: [describe specific issue]
Book type: [what it integrates with]
Error/behavior: [what's happening]

Please help troubleshoot using:
- Common issues checklist
- Decorator order validation
- Filter expression patterns
- Connection state handling
```

### Pattern 3: Advanced Features
```
Using /tmp/BDK_Expert_Guide.md advanced topics, help me implement [feature]:

Current book: [brief description]
Target feature: [specific capability needed]
Existing patterns to reference: [mention similar books]

Focus on:
- Following established patterns from existing books
- Proper error handling
- Natural language examples
- Type safety with Sensitive data
```

### Pattern 4: Blueprint Implementation
```
Reference both guides to help me implement FileStorageBlueprint for [service].

Service details:
- API endpoint patterns: [describe]
- Authentication method: [method]
- File operations supported: [list capabilities]

Steps needed:
1. Examine book-google drive.py as reference pattern
2. Implement all required blueprint methods
3. Create proper concepts (FileReference, FolderReference)
4. Handle filter expressions for file listing
5. Implement conflict_behavior patterns
6. Add comprehensive examples

Follow the exact blueprint interface requirements.
```

## ⚡ Pro Tips for Maximum Efficiency

### Always Start with Similar Books
```
Before writing any new book, examine existing ones:

For APIs: "First examine book-http and book-github patterns"
For CRM: "First examine book-salesforce and book-servicenow patterns" 
For Cloud: "First examine book-aws and book-azure patterns"
For Files: "First examine book-google drive.py and book-box patterns"
```

### Incremental Development
```
Build books one decorator at a time:

1. "Set up @book decorator with metadata following /tmp/CLAUDE_BDK_CONTEXT.md"
2. "Add @connect methods for authentication"  
3. "Implement @config properties for timeout/settings"
4. "Add first @procedure with natural language examples"
5. "Run bdk-lint and fix any issues before continuing"
6. "Add next @procedure..." (repeat)
```

### Validation Loop
```
After each major component:

"Run bdk-lint on the current book implementation and fix any validation issues. Focus on:
- Decorator syntax and order
- Docstring completeness  
- Type hints with Sensitive wrapper
- Natural language examples (not Python syntax)
- Input Concepts and Returns sections"
```

## 📋 Development Checklists

### Pre-Development Checklist
- [ ] Identified similar existing book for patterns
- [ ] Reviewed target service API documentation
- [ ] Understood authentication methods available
- [ ] Listed key operations/procedures needed
- [ ] Checked if blueprint pattern applies

### Implementation Checklist  
- [ ] Project structure follows BDK conventions
- [ ] @book decorator with proper metadata
- [ ] Connection methods use Sensitive[str] for secrets
- [ ] All procedures have comprehensive docstrings
- [ ] Examples use natural language (not Python)
- [ ] Filter expressions handled where applicable
- [ ] Error handling with descriptive messages
- [ ] Icon SVG file in data/ directory
- [ ] Tests written for key procedures

### Validation Checklist
- [ ] bdk-lint passes without errors
- [ ] All procedures tested with runtime client
- [ ] Natural language examples work correctly  
- [ ] Error cases handled gracefully
- [ ] Documentation complete and clear
- [ ] Follows patterns from similar books

## 🔍 Quick Reference Commands

### File Analysis
```bash
# Find similar books by examining existing ones
ls book-* | grep [service_type]

# Check book structure 
find book-[name]/src -name "*.py" | head -10

# Look for specific patterns
grep -r "FileStorageBlueprint" book-*/src/
grep -r "@procedure" book-*/src/ | head -5
```

### Development Commands
```bash
# Set up new book
mkdir book-[service] && cd book-[service]
poetry init
poetry add kognitos-bdk-api

# Validate during development
poetry run bdk-lint src/
poetry run pytest tests/

# Test procedures
bdk-cli describe [book_module].[BookClass]
bdk-cli invoke [book_module].[BookClass].[procedure_name]
```

## 📚 Common Integration Patterns

### REST API Integration
- Reference: `book-http`, `book-github`, `book-slack`
- Key patterns: HTTP client setup, error handling, pagination
- Authentication: API keys, OAuth, basic auth

### File Storage Integration  
- Reference: `book-google/drive.py`, `book-aws/s3.py`, `book-box`
- Key patterns: FileStorageBlueprint implementation
- Operations: Upload, download, list, move, copy, delete

### CRM/ERP Integration
- Reference: `book-salesforce`, `book-servicenow`, `book-netsuite` 
- Key patterns: Discovery, filter expressions, batch operations
- Features: Dynamic procedures, complex filtering, large datasets

### Database/Data Integration
- Reference: `book-yaml`, `book-odata`
- Key patterns: Query building, result transformation
- Operations: Read, write, query, transform

## 🚫 Common Pitfalls to Avoid

1. **Don't start from scratch** - Always examine similar books first
2. **Don't use Python syntax in examples** - Use natural language only  
3. **Don't forget Sensitive[str]** - Wrap all secrets and credentials
4. **Don't skip docstrings** - Every procedure needs full documentation
5. **Don't ignore connection_required** - Specify when connections needed
6. **Don't hardcode values** - Use @config for configurable settings
7. **Don't forget filter handling** - Implement visitors for query support
8. **Don't skip error handling** - Provide descriptive error messages
9. **Don't ignore linter** - Fix all bdk-lint issues before proceeding
10. **Don't forget examples** - Multiple natural language usage examples

## 🎉 Success Metrics

Your book is ready when:
- [ ] bdk-lint passes completely
- [ ] Runtime client can describe all procedures  
- [ ] Natural language examples work as documented
- [ ] Follows established patterns from similar books
- [ ] Handles errors gracefully with helpful messages
- [ ] All secrets properly wrapped in Sensitive type
- [ ] Documentation is complete and business-friendly

## 📞 When You Need Help

### For Architecture Questions
Reference `/tmp/BDK_Expert_Guide.md` sections:
- Architecture Overview
- Runtime Architecture  
- Advanced Topics

### For Development Issues
Reference `/tmp/CLAUDE_BDK_CONTEXT.md` sections:
- Common Mistakes to Avoid
- Debugging checklist
- Validation commands

### For Specific Patterns
Examine existing books:
```bash
# Find books with similar functionality
grep -r "[pattern_you_need]" book-*/src/
```

Remember: The goal is to create books that feel natural to use in plain English while being robust and maintainable in code. These guides provide everything you need to achieve BDK expertise quickly and effectively.