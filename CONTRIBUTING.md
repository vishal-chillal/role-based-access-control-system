# Contributing Guidelines

Thank you for your interest in contributing to the Office Access Control System! This document provides guidelines for contributing code and documentation.

## 🤝 Code of Conduct

Please be respectful and professional in all interactions. We're committed to providing a welcoming environment for all contributors.

## 📋 Before You Start

1. **Read the Documentation**
   - [README.md](../README.md) - Project overview
   - [ARCHITECTURE.md](ARCHITECTURE.md) - System design

2. **Set Up Your Environment**
   ```bash
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Verify Tests Pass**
   ```bash
   pytest
   ```

## 🐛 Reporting Issues

### Security Vulnerabilities
Do NOT create a public issue for security vulnerabilities.
Email `vishal.k3gster@gmail.com` instead.

### Bug Reports
Include:
- Python version
- FastAPI/SQLAlchemy versions
- Clear reproduction steps
- Expected vs actual behavior
- Relevant logs

### Feature Requests
- Describe the use case
- Explain why it's needed
- Suggest implementation approach (optional)

## ✨ Making Changes

### 1. Fork and Branch

```bash
# Fork the repository on GitHub
# Clone your fork
git clone https://github.com/vishal-k3gster/fast_rbac.git
cd fast_rbac

# Create a feature branch
git checkout -b feature/your-feature-name
# or for bug fixes
git checkout -b fix/issue-number
```

### 2. Code Style

**Python Style Guide:** PEP 8

```bash
# Check style
flake8 app/

# Auto-format (optional)
black app/
```

### 3. Type Hints

**ALL functions must have type hints:**

```python
# ✅ Good
def get_user_by_id(db: Session, user_id: int) -> User | str:
    """Get user by ID."""
    ...

# ❌ Bad - missing type hints
def get_user_by_id(db, user_id):
    ...
```

### 4. Docstrings

**ALL public functions, classes, and modules must have docstrings:**

```python
"""
Module docstring.

Brief description of module purpose.
"""

class UserService:
    """Service class for user management."""

    @staticmethod
    def create_user(db: Session, name: str, email: str, role_id: int) -> User | str:
        """
        Create a new user in the database.

        Args:
            db: Database session.
            name: Name of the user.
            email: Email of the user.
            role_id: ID of the user's role.

        Returns:
            Created User object or error reason string.
        """
```

**Docstring Format:**
- Use Google-style docstrings
- Include Args, Returns, Raises (if applicable)
- Keep descriptions concise but complete

### 5. Writing Tests

**Test Coverage Requirement:** >= 80%

```bash
pytest --cov=app --cov-report=html
```

**Test File Location:**
- Unit tests: `tests/unit/test_*.py`
- Integration tests: `tests/integration/test_*.py`

**Test Example:**

```python
def test_create_user_success(db: Session):
    """Test successful user creation."""
    # Arrange
    role = create_test_role(db, "HR")
    
    # Act
    result = UserService.create_user(
        db=db,
        name="John Doe",
        email="john@example.com",
        role_id=role.id,
        status="active"
    )
    
    # Assert
    assert isinstance(result, User)
    assert result.name == "John Doe"
    assert result.status == "active"

def test_create_user_duplicate_email(db: Session):
    """Test that duplicate emails are rejected."""
    # Arrange
    role = create_test_role(db, "HR")
    UserService.create_user(
        db=db,
        name="John",
        email="john@example.com",
        role_id=role.id,
        status="active"
    )
    
    # Act
    result = UserService.create_user(
        db=db,
        name="Jane",
        email="john@example.com",
        role_id=role.id,
        status="active"
    )
    
    # Assert
    assert result == UserManagementReason.USER_ALREADY_EXISTS
```

### 6. Commit Messages

Follow conventional commit format:

```
feat: add new feature
fix: resolve bug
docs: update documentation
refactor: restructure code
test: add or update tests
style: format code
chore: update dependencies
```

**Examples:**
```
feat(users): add user deactivation endpoint
fix(access): resolve race condition in access check
docs(api): update endpoint documentation
test(services): improve user service coverage to 95%
```

### 7. Running All Checks Before Commit

```bash
# Run tests with coverage
pytest --cov=app

# Check code style
ruff app/ tests/

# Format code
black app/ tests/

# Check type hints
mypy app/
```

## 🔄 Pull Request Process

### Before Submitting

1. **Update Your Branch**
   ```bash
   git fetch origin
   git rebase origin/main
   ```

2. **Run Full Test Suite**
   ```bash
   pytest --cov=app
   ```

3. **Verify Code Style**
   ```bash
   ruff app/ tests/
   black app/ tests/
   ```

### PR Description Template

```markdown
## Description
Brief description of changes.

## Type of Change
- [ ] Bug fix (non-breaking change fixing an issue)
- [ ] New feature (non-breaking change adding functionality)
- [ ] Breaking change (fix or feature that changes existing API)
- [ ] Documentation update

## How Has This Been Tested?
- [ ] Unit tests added/updated
- [ ] Integration tests added/updated
- [ ] Manual testing performed

## Checklist
- [ ] Code follows style guidelines (PEP 8)
- [ ] Self-review completed
- [ ] Comments added for complex logic
- [ ] Docstrings updated
- [ ] Tests added/updated
- [ ] All tests pass: `pytest`
- [ ] No new warnings introduced
```

### Review Process

1. Maintainer reviews code for:
   - Code quality and style
   - Test coverage
   - Documentation completeness
   - SOLID principles adherence

2. Requested changes should be:
   - Addressed in new commits (don't rebase after review starts)
   - Described in PR comments

3. Once approved:
   - PR will be squashed and merged to main
   - Your branch will be automatically deleted

## 📚 Documentation Contributions

### Updating Docs

1. Docs are in `docs/` directory
2. Use Markdown format
3. Keep lines < 100 characters where possible
4. Link to related docs

### Updating README

- Only if you've changed project structure
- Keep installation steps current
- Maintain consistency with other files

## 🚀 Development Workflow Examples

### Example 1: Adding a New Endpoint

```
1. Create router in app/api/routers/new_feature.py
2. Add schema in app/schemas/new_feature.py
3. Add service logic in app/services/new_feature_service.py
4. Add tests in tests/integration/test_new_feature_api.py
5. Add unit tests in tests/unit/test_new_feature_service.py
6. Update ARCHITECTURE.md with new flow
7. Update API endpoints docs
```

### Example 2: Fixing a Bug

```
1. Create test that reproduces bug
2. Fix code in service/model
3. Verify test passes
4. Run full test suite
5. Update CHANGELOG if needed
```

## ❓ Questions?

- Check existing [GitHub Issues](https://github.com/vishal-k3gster/fast_rbac/issues)
- Email: vishal.k3gster@gmail.com
- Create a new discussion for questions

## 📝 License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

**Thank you for contributing! Your efforts make this project better for everyone. 🙌**
