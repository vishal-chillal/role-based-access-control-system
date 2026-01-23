# 📚 Documentation Index

Welcome to the fast_rbac documentation! This index helps you navigate all available documentation.

## 🚀 Getting Started

**New to the project?** Start here:
1. [Project README](../README.md) - Project overview and quick start
2. [CONTRIBUTING.md](../CONTRIBUTING.md) - How to set up your development environment
3. [docs/ARCHITECTURE.md](ARCHITECTURE.md) - Understand the system design

## 📖 Documentation by Topic

### System Design & Architecture
- **[ARCHITECTURE.md](ARCHITECTURE.md)** - v1 system design, components, data flow, and design decisions
- **[v1-db-schema.md](v1-db-schema.md)** - Database schema, tables, relationships, and constraints
- **[ROADMAP.md](ROADMAP.md)** - Version evolution plan from v1 to v4

### API Documentation
- **[v1-api-endpoints.md](v1-api-endpoints.md)** - Complete REST API reference
  - Endpoint definitions
  - Request/response schemas
  - Status codes and error handling
  - Examples for each endpoint

### Development & Contribution
- **[../CONTRIBUTING.md](../CONTRIBUTING.md)** - Contribution guidelines
  - Setting up development environment
  - Code style and standards
  - Commit message conventions
  - Pull request process

### Testing
- **[TESTING_GUIDE.md](TESTING_GUIDE.md)** - Comprehensive testing guide
  - How to run tests
  - Writing new tests
  - Test patterns and best practices
  - Troubleshooting

- **[TEST_IMPROVEMENTS.md](TEST_IMPROVEMENTS.md)** - Test infrastructure improvements
  - Factory functions for test data
  - Fixture documentation
  - Testing best practices implemented

### Deployment & Operations (Planned)
- **[DEPLOYMENT.md](DEPLOYMENT.md)** - Deployment guide (v2+)
  - Environment setup
  - Docker configuration
  - Production checklist
  - Monitoring and logging

- **[API_SECURITY.md](API_SECURITY.md)** - Security guide (v2+)
  - Authentication strategy
  - Authorization patterns
  - Security best practices

- **[DATABASE.md](DATABASE.md)** - Database operations (v2+)
  - Migration strategy
  - Backup and restore
  - Performance optimization

---

## 🎯 Use Cases

### "I want to understand the project"
→ Read [ARCHITECTURE.md](ARCHITECTURE.md)

### "I want to contribute code"
→ Read [../CONTRIBUTING.md](../CONTRIBUTING.md)

### "I want to call the API"
→ Read [v1-api-endpoints.md](v1-api-endpoints.md)

### "I want to write tests"
→ Read [TESTING_GUIDE.md](TESTING_GUIDE.md)

### "I want to deploy to production"
→ Read [DEPLOYMENT.md](DEPLOYMENT.md) (planned)

### "I want to understand the database"
→ Read [v1-db-schema.md](v1-db-schema.md)

---

## 📊 Version Information

| Version | Status | Date | Focus |
|---------|--------|------|-------|
| **v1** | ✅ Complete | Current | Pure RBAC |
| **v2** | 📋 Planned | Next | RBAC + Groups |
| **v3** | 📋 Planned | Future | RBAC + ABAC |
| **v4** | 📋 Planned | Future | Policy Engine |

---

## 🔗 Quick Links

- [GitHub Repository](https://github.com/vishal/fast_rbac)
- [Project Issues](https://github.com/vishal/fast_rbac/issues)
- [API Base URL](http://localhost:8000/docs) - Swagger UI when running locally

---

## 📝 Document Versions

Each document includes a version indicator:
- **✅ v1 Ready** - Applies to current version
- **📋 v2+ Planned** - Will be updated in future versions
- **⚠️ Work in Progress** - Still being developed

---

## 💡 Tips

- Use **Ctrl+F** (or **Cmd+F**) to search within documents
- Most documents link to related content
- Code examples show Python, SQL, and API calls
- Each API endpoint includes `curl` examples

---

## 📧 Questions?

If you can't find what you're looking for:
1. Check the search functionality
2. Review [CONTRIBUTING.md](../CONTRIBUTING.md) for common setup issues
3. Open an issue on GitHub

---

**Last Updated**: January 2026  
**Version**: 1.0
