# Testing Quick Reference Guide

## Running Tests

### All Tests
```bash
pytest tests/
```

### Unit Tests Only
```bash
pytest tests/unit/ -v
```

### Integration Tests Only
```bash
pytest tests/integration/ -v
```

### Specific Test File
```bash
pytest tests/unit/test_user_service.py -v
pytest tests/integration/test_user_api.py -v
```

### Specific Test Function
```bash
pytest tests/unit/test_user_service.py::test_create_user_with_valid_role -v
```

### With Coverage Report
```bash
pytest tests/ --cov=app --cov-report=html
```

## Test Structure

### Unit Tests
**Location**: `tests/unit/`
- Test service layer logic directly (no HTTP)
- Use database fixtures with automatic rollback
- Test isolation guaranteed per test

**Key Files**:
- `conftest.py` - Fixtures: `db_session`, `role_and_door_factory`, `user_factory`, `access_card_factory`
- `test_role_service.py` - Role CRUD operations
- `test_user_service.py` - User management
- `test_door_service.py` - Door management
- `test_access_card_service.py` - Access card operations
- `test_role_door_service.py` - Role-door mappings
- `test_access_control_service.py` - Access control logic

### Integration Tests
**Location**: `tests/integration/`
- Test full API endpoints via HTTP
- Use TestClient to make requests
- Database reset before test session

**Key Files**:
- `conftest.py` - Fixtures: `reset_integration_db`, `role_and_door_factory`, `user_factory`, `access_card_factory`
- `test_health.py` - Health check endpoint
- `test_role_api.py` - Role endpoints
- `test_user_api.py` - User endpoints
- `test_door_api.py` - Door endpoints
- `test_access_card_api.py` - Access card endpoints
- `test_role_door_api.py` - Role-door mapping endpoints
- `test_access_api.py` - Access control endpoint

### Test Factories
**Location**: `tests/factories/`
- Generate consistent test data payloads
- Used by both unit and integration tests

**Available Functions**:
```python
from tests.factories import (
    build_role_payload,
    build_door_payload,
    build_user_payload,
    build_access_card_payload
)
```

## Common Test Patterns

### Unit Test Pattern
```python
def test_something(db_session, role_and_door_factory):
    """Test description with expected behavior."""
    # Arrange: Setup test data
    roles, doors = role_and_door_factory(roles=1, doors=1)
    
    # Act: Perform operation
    result = SomeService.do_something(db=db_session, ...)
    
    # Assert: Verify outcome
    assert_that(result).is_equal_to(expected_value)
```

### Integration Test Pattern
```python
def test_something(role_and_door_factory, user_factory):
    """Test description with expected behavior."""
    # Arrange: Create data via API
    roles, doors = role_and_door_factory(client=client, roles=1)
    
    # Act: Make HTTP request
    response = client.post("/api/v1/users/", json=payload)
    
    # Assert: Check response
    assert_that(response.status_code).is_equal_to(201)
```

## Fixtures Usage

### `role_and_door_factory`

**Unit Tests (Direct Service Calls)**:
```python
roles, doors = role_and_door_factory(
    roles=2,           # Create 2 roles
    doors=3,           # Create 3 doors
    prefix="test_"     # Prefix for names
)
```

**Integration Tests (HTTP Calls)**:
```python
roles, doors = role_and_door_factory(
    client=client,     # Required: TestClient instance
    roles=2,
    doors=3,
    prefix="test_"
)
```

### `user_factory`

**Unit Tests**:
```python
users = user_factory(
    users=3,           # Create 3 users
    prefix="test_",    # Name prefix
    role_id=role.id    # Optional: specific role
)
# Auto-creates role if role_id not provided
```

**Integration Tests**:
```python
users = user_factory(
    client=client,     # Required for integration
    users=3,
    prefix="test_",
    role_id=role_id
)
```

### `access_card_factory`

**Unit Tests**:
```python
cards, user_id = access_card_factory(
    cards=2,           # Create 2 cards
    prefix="test_",
    user_id=user.id,   # Optional
    is_active=True     # Card state
)
```

**Integration Tests**:
```python
cards = access_card_factory(
    client=client,     # Required for integration
    cards=2,
    prefix="test_",
    user_id=user_id,
    is_active=True
)
```

## Assertion Patterns

### Common Assertions
```python
# Equality
assert_that(value).is_equal_to(expected)

# Boolean
assert_that(flag).is_true()
assert_that(flag).is_false()

# Type checking
assert_that(obj).is_instance_of(MyClass)
assert_that(obj).is_type_of(MyClass)

# None/Empty
assert_that(value).is_none()
assert_that(value).is_not_none()
assert_that(list).is_empty()
assert_that(list).is_not_empty()

# Collections
assert_that(list).is_length(3)
assert_that(list).contains(item1, item2)
assert_that(list).does_not_contain(item)

# With description
assert_that(value).described_as(
    "Clear failure message"
).is_equal_to(expected)
```

## Test Data Generation

### Generate Role Payload
```python
from tests.factories import build_role_payload

payload = build_role_payload(prefix="test_")
# Returns: {"name": "test_Role-a1b2c3d4", "description": "..."}
```

### Generate User Payload
```python
from tests.factories import build_user_payload

payload = build_user_payload(
    prefix="test_",
    role_id=1,
    status="active"
)
# Returns: {"name": "test_User-...", "email": "...", "role_id": 1, "status": "active"}
```

### Generate Door Payload
```python
from tests.factories import build_door_payload

payload = build_door_payload(prefix="test_")
# Returns: {"name": "test_Door-...", "floor": <random 1-5>}
```

### Generate Access Card Payload
```python
from tests.factories import build_access_card_payload

payload = build_access_card_payload(
    prefix="test_",
    user_id=1,
    is_active=True
)
# Returns: {"card_uid": "test_card-...", "user_id": 1, "is_active": True}
```

## Troubleshooting

### Test Fails with 404 Errors
**Cause**: Endpoint prefix mismatch
**Solution**: Ensure all endpoint URLs include `/api/v1` prefix
```python
# Correct
response = client.post("/api/v1/roles/", json=payload)

# Incorrect (will get 404)
response = client.post("/roles/", json=payload)
```

### Database Transaction Errors in Unit Tests
**Cause**: Uncommitted changes or session isolation issues
**Solution**: Use `db_session` fixture which handles rollback automatically
```python
def test_something(db_session):  # Use fixture
    # db_session is automatically rolled back after test
    pass
```

### Factory Returns Wrong Data Type
**Cause**: Wrong factory usage between unit and integration tests
**Solution**: 
- Unit tests: Don't pass `client` parameter
- Integration tests: Always pass `client=client`

### Tests Pass Individually but Fail in Suite
**Cause**: Test isolation issues or shared state
**Solution**: Fixtures handle isolation automatically; check for global state

## Performance Tips

### Run Fast Unit Tests
```bash
pytest tests/unit/ -v
# Runs only service layer tests (no HTTP overhead)
```

### Parallel Test Execution
```bash
pytest tests/ -n auto  # Requires pytest-xdist
```

### Skip Slow Tests
```bash
pytest tests/ -m "not slow"  # Requires markers in conftest
```

## Debugging Tests

### Show Print Statements
```bash
pytest tests/ -v -s  # -s shows stdout
```

### Stop on First Failure
```bash
pytest tests/ -x  # Stop on first failure
```

### Drop into Debugger on Failure
```bash
pytest tests/ --pdb  # Opens pdb on failure
```

### Show Full Diff
```bash
pytest tests/ -vv  # More verbose output
```

## Best Practices

1. **One assertion per test** - Keep tests focused
2. **Use descriptive names** - `test_create_user_with_invalid_role_fails`
3. **Use fixtures** - Avoid repeated setup code
4. **Keep tests isolated** - No dependencies between tests
5. **Use factories** - Generate consistent test data
6. **Add descriptions** - Use `described_as()` for clarity
7. **Test edge cases** - Valid inputs, invalid inputs, boundary conditions
8. **Clean code** - Remove debug statements and print()
9. **Document fixtures** - Clear docstrings for custom fixtures
10. **Review coverage** - Ensure important paths are tested

## Resources

- **Test Infrastructure Doc**: `docs/TEST_IMPROVEMENTS.md`
- **API Endpoints Doc**: `docs/v1-api-endpoints.md`
- **Database Schema Doc**: `docs/v1-db-schema.md`
- **Architecture Doc**: `docs/ARCHITECTURE.md`
- **Pytest Docs**: https://docs.pytest.org/
- **AssertPy Docs**: https://assertpy.github.io/

