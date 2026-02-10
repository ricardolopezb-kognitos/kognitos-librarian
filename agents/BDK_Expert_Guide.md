# BDK (Book Development Kit) Expert Guide

## Executive Summary

The BDK (Book Development Kit) is a comprehensive ecosystem for building integration scripts ("books") that enable the Kognitos platform to connect with various third-party services and APIs. The BDK provides a Python-based SDK, runtime environment, and supporting tools to create, test, deploy, and manage these integrations.

## Architecture Overview

### Core Components

#### 1. BDK API (Python SDK)
**Location:** `bdk-api/`
**Purpose:** The foundational Python SDK that provides decorators, base classes, and utilities for building books.

**Key Modules:**
- `kognitos.bdk.decorators`: Core decorators for book development
  - `@book`: Defines a book class with metadata (name, icon, tags)
  - `@procedure`: Defines book procedures/actions with English-like signatures
  - `@connect`: Defines connection/authentication methods
  - `@config`: Defines configuration properties
  - `@discover`/`@discoverables`: For dynamic discovery of capabilities
  - `@concept`: Defines data concepts/types
  - `@blueprint`: Defines reusable patterns (like FileStorageBlueprint)
  - `@oauth`/`@oauthtoken`: OAuth authentication support

- `kognitos.bdk.api`: Core API classes
  - `FilterExpression`: Query/filter expression support
  - `NounPhrase`/`NounPhrases`: Natural language parsing
  - `Sensitive`: Type wrapper for sensitive data (passwords, tokens)
  - `Discoverable`: Dynamic discovery interface
  - `Question`/`ask`: Interactive question/answer flow

- `kognitos.bdk.blueprints`: Reusable patterns
  - `FileStorageBlueprint`: Standard interface for file storage services

- `kognitos.bdk.typing`: Type definitions
- `kognitos.bdk.reflection`: Runtime reflection utilities
- `kognitos.bdk.docstring`: Documentation parsing

#### 2. BDK Runtime
**Location:** `bdk-runtime/`
**Purpose:** The Rust-based runtime that executes books and provides the BCI (Book Component Interface) for communication.

**Key Components:**
- Written in Rust for performance and reliability
- Provides BCI 3 protocol implementation
- Supports multiple deployment modes:
  - Kubernetes (via controller)
  - AWS Lambda
  - gRPC server
  - HTTP server
  - Local development with ngrok

**Crate Structure:**
- `bdk-runtime-core`: Core runtime logic
- `bdk-runtime-python`: Python interpreter integration
- `bdk-runtime-server-*`: Various server implementations
- `bdk-runtime-client-*`: Client implementations
- `bdk-runtime-transform-*`: Data transformation layers
- `bdk-runtime-k8s-*`: Kubernetes integration

#### 3. BDK Runtime Client
**Location:** `bdk-runtime-client/`
**Purpose:** Python client library for communicating with the BDK runtime using BCI 3 protocol.

**Features:**
- Pluggable transport mechanism (Lambda, gRPC, etc.)
- Protocol buffer-based communication
- Promise-based async handling
- Book authentication descriptors
- Serialization/deserialization utilities

#### 4. BDK Runtime Client CLI
**Location:** `bdk-runtime-client-cli/`
**Purpose:** Command-line interface for interacting with books directly.

**Capabilities:**
- Describe book procedures
- Invoke book procedures
- Test books locally
- Debug book execution

## Book Development Patterns

### Basic Book Structure

```python
from kognitos.bdk.decorators import book, procedure, connect, config
from kognitos.bdk.api import FilterExpression, Sensitive
from kognitos.bdk.typing import Sensitive

@book(
    name="My Service",
    icon="data/icon.svg",
    noun_phrase="my service",
    tags=["category1", "category2"]
)
class MyServiceBook:
    """
    Book description for My Service integration.
    
    Author:
      Kognitos, Inc.
    """
    
    def __init__(self):
        self._connection = None
        self._timeout = 30.0
    
    @property
    @config(default_value=30.0)
    def timeout(self) -> float:
        """Get/set timeout value."""
        return self._timeout
    
    @connect(name="API Key", noun_phrase="api key authentication")
    def connect_with_api_key(self, api_key: Sensitive[str]):
        """
        Connect using API key authentication.
        
        Arguments:
            api_key: The API key for authentication
            
        Labels:
            api_key: API Key
        """
        # Connection logic here
        pass
    
    @procedure("to retrieve items")
    def get_items(
        self,
        filter_expression: Optional[FilterExpression] = None
    ) -> List[Dict[str, Any]]:
        """
        Retrieve items from the service.
        
        Input Concepts:
            the filter expression: Optional filter to apply
            
        Returns:
            List of items
            
        Example 1:
            Retrieve all items
            >>> retrieve items from my service
            
        Example 2:
            Retrieve filtered items
            >>> retrieve items from my service whose "status" is "active"
        """
        # Implementation here
        pass
```

### Blueprint Pattern

Blueprints define reusable interfaces that multiple books can implement:

```python
from kognitos.bdk.blueprints import FileStorageBlueprint

@book(name="cloud storage")
class CloudStorageBook(FileStorageBlueprint):
    """Implements file storage operations for cloud provider."""
    
    # Must implement all blueprint procedures:
    # - get_root_folder()
    # - get_folder(path)
    # - list_items(folder, filter_expression)
    # - rename_item(item, name, conflict_behavior)
    # - delete_an_item(item)
    # - download_item(file)
    # - create_folder(folder, name, conflict_behavior)
    # - upload_file_to_folder(file, folder, name, conflict_behavior)
    # - copy_item(item, folder, conflict_behavior)
    # - move_item(item, folder, conflict_behavior)
```

### Discovery Pattern

For dynamic capabilities based on the connected instance:

```python
@discover
def discover_procedures(self, what: str) -> List[BookProcedureDescriptor]:
    """Dynamically discover available procedures."""
    # Query the connected service for available operations
    # Return procedure descriptors
    pass

@discoverables
def get_discoverables(self, search: Optional[str], limit: Optional[int], offset: Optional[int]) -> List[Discoverable]:
    """Get list of discoverable entities."""
    # Return entities that can be discovered
    pass

@invoke
def handle_discover(self, procedure_id: str, **kwargs):
    """Handle the called discovered procedure"""
    # handle the procedure based on the procedure_id
    pass
```

### Filter Expression Handling

Books can process filter expressions for querying:

```python
from kognitos.bdk.api import FilterExpressionVisitor

class MyFilterVisitor(FilterExpressionVisitor):
    def visit_binary_expression(self, expr: FilterBinaryExpression):
        # Handle binary operations (AND, OR, EQ, etc.)
        pass
    
    def visit_unary_expression(self, expr: FilterUnaryExpression):
        # Handle unary operations (NOT, IS_NULL, etc.)
        pass

# In procedure:
if filter_expression:
    visitor = MyFilterVisitor()
    filter_expression.accept(visitor)
    # Use visitor.filters to build query
```

## Existing Books Reference

### Integration Categories

#### Cloud Platforms
- **book-aws**: Amazon Web Services (S3, Lambda, EC2, etc.)
- **book-azure**: Microsoft Azure services
- **book-google**: Google Cloud and Workspace services
- **book-microsoft**: Microsoft 365 and related services

#### CRM & Business Applications
- **book-salesforce**: Salesforce CRM integration
- **book-servicenow**: ServiceNow ITSM platform
- **book-netsuite**: NetSuite ERP system
- **book-sap**: SAP enterprise systems

#### Communication & Collaboration
- **book-slack**: Slack messaging
- **book-twilio**: Twilio SMS/voice services
- **book-notion**: Notion workspace
- **book-asana**: Asana project management
- **book-monday**: Monday.com work OS

#### Developer Tools
- **book-github**: GitHub repository operations
- **book-pagerduty**: PagerDuty incident management

#### Data & Files
- **book-sftp**: SFTP file transfer
- **book-box**: Box cloud storage
- **book-yaml**: YAML file processing

#### Web Services
- **book-http**: Generic HTTP/REST operations
- **book-soap**: SOAP web services
- **book-odata**: OData protocol support

#### Other Services
- **book-spotify**: Spotify music service
- **book-reddit**: Reddit social platform
- **book-openweather**: OpenWeather API
- **book-zendesk**: Zendesk customer service

## Supporting Tools

### BDK Linter
**Location:** `bdk-linter/`
**Purpose:** Pylint extension for validating book conformance to BCI 3 standards.

**Features:**
- Validates decorator usage
- Checks docstring format
- Ensures proper procedure signatures
- Validates type hints

### BDK Library UI
**Location:** `bdk-library-ui/`
**Purpose:** Web UI for browsing and managing available books.

### BDK Librarian
**Location:** `bdk-librarian/`
**Purpose:** Book library management and cataloging.

### BDK Proto
**Location:** `bdk-proto/`
**Purpose:** Protocol buffer definitions for BCI communication.

## Development Workflow

### 1. Creating a New Book

```bash
# Create new book project
cookiecutter git+ssh://git@github.com/kognitos/bdk-kognitos-template.git
```

### 2. Book Implementation Checklist

- [ ] Define book class with `@book` decorator
- [ ] Add comprehensive docstring with Author section
- [ ] Implement `__init__` method
- [ ] Add connection methods with `@connect`
- [ ] Add configuration properties with `@config`
- [ ] Implement procedures with `@procedure`
- [ ] Add proper type hints and `Sensitive` wrapper for secrets
- [ ] Include docstrings with Input Concepts, Returns, and Examples
- [ ] Handle filter expressions if applicable
- [ ] Implement discovery if dynamic capabilities needed
- [ ] Add icon SVG in data/ directory
- [ ] Write comprehensive tests

### 3. Testing Books

```bash
poetry run format
poetry run lint
poetry run type-check
poetry run tests
```

### 4. Deployment

Books are deployed as Python packages and loaded by the BDK runtime:

1. Package the book using poetry
2. Upload to package registry
3. Configure runtime to load the book
4. Books are executed in isolated Python environments

## Best Practices

### 1. Error Handling
- Use descriptive error messages
- Catch and transform service-specific exceptions
- Provide helpful context in error messages

### 2. Authentication
- Always use `Sensitive` type for secrets
- Support multiple authentication methods when possible
- Store credentials securely, never log them

### 3. Documentation
- Every procedure needs comprehensive docstring
- Include multiple usage examples
- Document all Input Concepts and return types
- Use clear, business-friendly language

### 4. Performance
- Implement pagination for large result sets
- Use appropriate timeouts
- Cache connections when possible
- Minimize API calls through batch operations

### 5. Filter Support
- Implement filter visitors for query optimization
- Map filters to native service query languages
- Support common filter patterns

### 6. Type Safety
- Use proper type hints throughout
- Define concepts for complex data structures
- Validate input types and ranges

## Common Patterns

### Pagination Pattern
```python
@procedure("to retrieve all items")
def get_all_items(self) -> List[Dict]:
    all_items = []
    page_token = None
    
    while True:
        response = self._api.list_items(page_token=page_token)
        all_items.extend(response['items'])
        
        page_token = response.get('next_page_token')
        if not page_token:
            break
    
    return all_items
```

### Retry Pattern
```python
import time
from typing import TypeVar, Callable

T = TypeVar('T')

def retry_with_backoff(
    func: Callable[[], T],
    max_retries: int = 3,
    base_delay: float = 1.0
) -> T:
    for attempt in range(max_retries):
        try:
            return func()
        except Exception as e:
            if attempt == max_retries - 1:
                raise
            time.sleep(base_delay * (2 ** attempt))
```

### Batch Operation Pattern
```python
@procedure("to create multiple items")
def create_items(self, items: List[Dict]) -> List[Dict]:
    BATCH_SIZE = 100
    created = []
    
    for i in range(0, len(items), BATCH_SIZE):
        batch = items[i:i + BATCH_SIZE]
        response = self._api.batch_create(batch)
        created.extend(response['created'])
    
    return created
```

## Debugging and Troubleshooting

### Common Issues

1. **Import Errors**
   - Ensure kognitos-bdk-api is installed
   - Check Python path configuration
   - Verify package structure

2. **Decorator Issues**
   - Decorators must be applied in correct order
   - Ensure proper decorator arguments
   - Check for missing docstrings

3. **Runtime Errors**
   - Enable debug logging
   - Use runtime client CLI for testing
   - Check connection state before procedures

4. **Filter Expression Issues**
   - Implement visitor pattern correctly
   - Handle all operator types
   - Test with various filter combinations

### Logging
```python
import logging

logger = logging.getLogger(__name__)

# In procedures:
logger.debug("Processing request: %s", request)
logger.info("Retrieved %d items", len(items))
logger.error("API call failed: %s", error)
```

## Advanced Topics

### Custom Concepts
```python
from dataclasses import dataclass
from kognitos.bdk.decorators import concept

@dataclass
@concept(is_a="customer record")
class Customer:
    id: str
    name: str
    email: str
    status: str
```

### OAuth Implementation
```python
@oauth(
    provider="custom",
    authorization_url="https://api.service.com/oauth/authorize",
    token_url="https://api.service.com/oauth/token"
)
def oauth_config(self):
    return {
        "client_id": self.client_id,
        "client_secret": self.client_secret,
        "scope": "read write"
    }
```

### Dynamic Discovery
```python
@discover
def discover_procedures(self) -> List[BookProcedureDescriptor]:
    # Query service for available operations
    operations = self._api.get_operations()
    
    procedures = []
    for op in operations:
        procedures.append(
            BookProcedureDescriptor(
                name=f"to {op['name']}",
                description=op['description'],
                parameters=op['parameters'],
                returns=op['returns']
            )
        )
    
    return procedures
```

## Runtime Architecture

### Execution Flow
1. User invokes procedure through natural language
2. Runtime parses and matches to book procedure
3. Runtime loads book in isolated Python environment
4. Procedure executed with parameter binding
5. Results serialized and returned via BCI protocol

### Transport Layers
- **gRPC**: High-performance RPC communication
- **Lambda**: Serverless execution on AWS
- **HTTP**: REST-based communication
- **Ngrok**: Local development with public endpoint

### Security
- Isolated execution environments
- Credential encryption
- Secure transport protocols
- Access control and authorization

## Using This Guide with Claude Code for Book Development

### Quick Start Workflow

#### 1. ALWAYS START BY EXAMINING SIMILAR BOOKS
Before writing any code, look at existing books that match the integration type:
- For file storage: Check `book-google`, `book-aws`, `book-azure`, `book-box`
- For APIs: Check `book-http`, `book-github`, `book-slack`
- For CRM/ERP: Check `book-salesforce`, `book-servicenow`, `book-netsuite`
- For databases/data: Check `book-yaml`, `book-odata`

#### 2. ESSENTIAL IMPORTS TEMPLATE
```python
from kognitos.bdk.decorators import book, procedure, connect, config
from kognitos.bdk.api import FilterExpression, Sensitive, Discoverable
from kognitos.bdk.typing import Sensitive
```

#### 3. BOOK CLASS STRUCTURE TEMPLATE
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

#### 4. CRITICAL DECORATOR PATTERNS

**Connection Methods:**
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

**Procedures:**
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

#### 5. DOCUMENTATION REQUIREMENTS

Every procedure MUST have:
1. **Docstring** with description
2. **Input Concepts** section listing parameters
3. **Returns** section describing output
4. **Example** sections showing usage in natural language

#### 6. COMMON PATTERNS TO IMPLEMENT

**Filter Expression Handling:**
```python
if filter_expression:
    visitor = MyFilterVisitor()
    filter_expression.accept(visitor)
    # Use visitor.filters to build query
```

**Error Handling:**
```python
try:
    result = self._client.api_call()
except ServiceSpecificError as e:
    raise ValueError(f"Failed to retrieve items: {e}")
```

**Pagination:**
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

#### 7. TESTING CHECKLIST

Before considering a book complete:
- [ ] All procedures have comprehensive docstrings
- [ ] Examples use natural language (not Python syntax)
- [ ] Sensitive data uses `Sensitive[str]` type
- [ ] Filter expressions are properly handled
- [ ] Error messages are descriptive
- [ ] Connection state is checked before operations
- [ ] Timeouts are configurable
- [ ] Icon SVG exists in data/ directory

#### 8. FILE STRUCTURE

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

#### 9. BLUEPRINT IMPLEMENTATION

If implementing a blueprint (like FileStorageBlueprint):
1. Inherit from the blueprint class
2. Implement ALL required methods
3. Use the blueprint's concepts (FileReference, FolderReference)
4. Follow the exact method signatures

#### 10. VALIDATION COMMANDS

```bash
# Run linter to check compliance
bdk-lint src/myservice_book/

# Test locally
pytest tests/

# Test with CLI
bdk-cli describe myservice_book.MyServiceBook
```

### Key Rules for Claude Code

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

### Common Mistakes to Avoid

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

### Quick Commands for Claude Code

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

### When You're Stuck

1. Look at similar existing books
2. Check the filter implementation in book-http or book-salesforce
3. Review the blueprint pattern in book-google (FileStorageBlueprint)
4. Examine discovery pattern in book-salesforce
5. Study OAuth implementation in book-google or book-microsoft

### Development Workflow with Claude Code

#### Step 1: Analysis Phase
```
"Examine book-[similar] to understand the patterns for [type] integrations, then analyze [service] API documentation"
```

#### Step 2: Structure Setup
```
"Set up a new book project structure for book-[service] following BDK conventions, based on the pattern from book-[similar]"
```

#### Step 3: Incremental Development
Work on one decorator at a time:
1. Start with `@book` and class structure
2. Add `@connect` methods
3. Implement `@config` properties  
4. Build `@procedure` methods one by one

#### Step 4: Validation Loop
After each major addition:
```
"Run bdk-lint on the current book and fix any issues"
```

#### Step 5: Example-Driven Development
For each procedure, provide real examples:
```
"Add a procedure to retrieve customer records. Here's how users should call it:
- 'retrieve all customers from service'
- 'retrieve customers whose status is active'
- 'retrieve customer with id 12345'"
```

## Conclusion

The BDK ecosystem provides a comprehensive framework for building integrations that bridge natural language processing with programmatic APIs. By following the patterns and practices outlined in this guide, developers can create robust, maintainable books that seamlessly integrate with the Kognitos platform.

Key success factors:
- Understand the decorator-based architecture
- Follow established patterns from existing books
- Write comprehensive documentation
- Test thoroughly with the runtime client
- Leverage blueprints for common patterns
- Implement proper error handling and logging

This guide serves as a foundation for BDK expertise. As the ecosystem evolves, new patterns and capabilities will emerge, but the core principles of declarative configuration, natural language mapping, and robust integration remain constant.

Remember: The best book is one that feels natural to use in plain English while being robust and well-documented in code.