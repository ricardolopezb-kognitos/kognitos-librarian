# Claude Code BDK Development Context

## Quick Reference for Building Books

When helping to build a new BDK book, follow this streamlined workflow:

### 1. ALWAYS START BY EXAMINING SIMILAR BOOKS
Before writing any code, look at existing books that match the integration type:
- For file storage: Check `book-google`, `book-aws`, `book-azure`, `book-box`
- For APIs: Check `book-http`, `book-github`, `book-slack`
- For CRM/ERP: Check `book-salesforce`, `book-servicenow`, `book-netsuite`
- For databases/data: Check `book-yaml`, `book-odata`

### 2. ESSENTIAL IMPORTS
```python
from kognitos.bdk.decorators import book, procedure, connect, config
from kognitos.bdk.api import FilterExpression, Sensitive, Discoverable
from kognitos.bdk.typing import Sensitive
```

### 3. BOOK CLASS STRUCTURE TEMPLATE
```python
@book(
    name="Service Name",  # Display name
    icon="data/icon.svg",  # Icon path
    noun_phrase="service",  # How it's referenced in natural language
    tags=["category"]  # Classification tags
)
class ServiceNameBook:
    """
    One-line description of what this book does.
    
    Detailed description explaining the integration capabilities,
    what operations are supported, and any special features.
    
    Author:
      Kognitos, Inc.
    """
    
    def __init__(self):
        self._client = None
        self._timeout = 30.0
```

### 4. CRITICAL DECORATOR PATTERNS

#### Connection Methods
```python
@connect(noun_phrase="api key authentication")
def connect_with_api_key(self, api_key: Sensitive[str]):
    """
    Connect using API key.
    
    Arguments:
        api_key: The API key for authentication
        
    Labels:
        api_key: API Key
    """
```

#### Procedures
```python
@procedure("to retrieve items", connection_required=True)
def get_items(self, filter_expression: Optional[FilterExpression] = None) -> List[Dict]:
    """
    Retrieve items from service.
    
    Input Concepts:
        the filter expression: Optional filter to apply
        
    Returns:
        List of items
        
    Example 1:
        Basic retrieval
        >>> retrieve items from service
        
    Example 2:
        With filter
        >>> retrieve items from service whose "status" is "active"
    """
```

### 5. DOCUMENTATION REQUIREMENTS

Every procedure MUST have:
1. **Docstring** with description
2. **Input Concepts** section listing parameters
3. **Returns** section describing output
4. **Example** sections showing usage in natural language

### 6. COMMON PATTERNS TO IMPLEMENT

#### Filter Expression Handling
```python
if filter_expression:
    visitor = MyFilterVisitor()
    filter_expression.accept(visitor)
    # Use visitor.filters to build query
```

#### Error Handling
```python
try:
    result = self._client.api_call()
except ServiceSpecificError as e:
    raise ValueError(f"Failed to retrieve items: {e}")
```

#### Pagination
```python
all_items = []
page_token = None
while True:
    response = self._client.list(page_token=page_token)
    all_items.extend(response['items'])
    page_token = response.get('next_page_token')
    if not page_token:
        break
return all_items
```

### 7. TESTING CHECKLIST

Before considering a book complete:
- [ ] All procedures have comprehensive docstrings
- [ ] Examples use natural language (not Python syntax)
- [ ] Sensitive data uses `Sensitive[str]` type
- [ ] Filter expressions are properly handled
- [ ] Error messages are descriptive
- [ ] Connection state is checked before operations
- [ ] Timeouts are configurable
- [ ] Icon SVG exists in data/ directory

### 8. FILE STRUCTURE

```
book-myservice/
├── src/
│   └── myservice_book/
│       ├── __init__.py
│       ├── myservice_book.py  # Main book class
│       ├── filter.py          # Filter visitor if needed
│       ├── concepts.py        # Custom concepts/types
│       └── data/
│           └── icon.svg       # Book icon
├── tests/
│   └── test_myservice_book.py
├── pyproject.toml
└── README.md
```

### 9. BLUEPRINT IMPLEMENTATION

If implementing a blueprint (like FileStorageBlueprint):
1. Inherit from the blueprint class
2. Implement ALL required methods
3. Use the blueprint's concepts (FileReference, FolderReference)
4. Follow the exact method signatures

### 10. VALIDATION COMMANDS

```bash
# Run linter to check compliance
bdk-lint src/myservice_book/

# Test locally
pytest tests/

# Test with CLI
bdk-cli describe myservice_book.MyServiceBook
```

## Key Rules for Claude Code

1. **NEVER create a book from scratch** - Always examine similar existing books first
2. **ALWAYS use Sensitive[str]** for passwords, tokens, keys
3. **NEVER use Python syntax in examples** - Use natural language
4. **ALWAYS include Author: Kognitos, Inc.** in docstring
5. **CHECK connection state** before any operation that needs it
6. **FOLLOW the exact decorator syntax** - Order matters
7. **TEST filter expressions** with multiple scenarios
8. **PROVIDE multiple examples** for each procedure
9. **USE descriptive error messages** that help users
10. **IMPLEMENT standard patterns** (pagination, retry, batch) consistently

## Common Mistakes to Avoid

1. ❌ Missing docstrings or incomplete documentation
2. ❌ Not wrapping secrets in Sensitive type
3. ❌ Using Python syntax in procedure examples
4. ❌ Forgetting connection_required parameter
5. ❌ Not handling filter expressions
6. ❌ Missing Input Concepts or Returns sections
7. ❌ Incorrect decorator order or syntax
8. ❌ Not following naming conventions
9. ❌ Hardcoding configuration values
10. ❌ Not checking existing books for patterns

## Quick Commands

```bash
# Create new book project
mkdir book-newservice && cd book-newservice
poetry init
poetry add kognitos-bdk-api

# Copy structure from similar book
cp -r ../book-similar/src ./
# Then modify for your service

# Run linter
poetry run bdk-lint src/

# Run tests  
poetry run pytest

# Build package
poetry build
```

## When You're Stuck

1. Look at similar existing books
2. Check the filter implementation in book-http or book-salesforce
3. Review the blueprint pattern in book-google (FileStorageBlueprint)
4. Examine discovery pattern in book-salesforce
5. Study OAuth implementation in book-google or book-microsoft

Remember: The best book is one that feels natural to use in plain English while being robust and well-documented in code.