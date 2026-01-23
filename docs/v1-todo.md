# End-to-End TODO List (Versioned & Practical)

## Phase 0 – Planning [x]

- [x] Problem statement
- [x] Scope definition (v1 RBAC)
- [x] DB schema & access flow
- [x] API endpoint design

## Phase 1 – Project Skeleton [x]

- [x] Create virtual environment (local only)
- [x] Create FastAPI app skeleton
- [x] Define folder structure (api, services, models, db)
- [x] Add Pydantic request/response models
- [x] Add basic health check endpoint
- [x] Add config management (env variables)

## Phase 2 – Database Layer [x]

- [x] Setup SQLAlchemy models
- [x] Setup DB session & engine
- [x] Add Alembic migrations
- [x] Create initial migration for v1 schema
- [x] Alembic migration cleanup & single source of truth
- [x] CI-safe migration execution
- [x] Seed roles & doors (optional)

## Phase 3 – Core Business Logic [x]

- [x] Implement role management service
- [x] Implement door management service
- [x] Implement role–door access service
- [x] Implement user management service
- [x] Implement access-check logic (core)
- [x] Centralized structured logging
- [x] Log access decisions with reasons
- [ ] Add request/response logging middleware (optional)

## Phase 4 – API Implementation [ ]

- [x] Implement access check API
- [x] Implement role APIs
- [x] Implement door APIs
- [x] Implement user APIs
- [x] Implement access card APIs
- [x] Central HTTP status mapping
- [x] Consistent error response structure
- [x] Input validation edge cases

## Phase 5 – Testing [ ]

- [x] Unit tests for access logic
- [x] Integration tests for core APIs (role, door, access, role-door)
- [x] Enforce minimum coverage threshold
- [x] Separate unit and integration databases
- [x] Factory-based test data creation
- [x] Reliable teardown & cleanup strategy
- [x] Integration tests for User APIs
- [x] Integration tests for Access card APIs
- [ ] E2E tests for full access flow
- [ ] Negative E2E scenarios
- [x] Add pytest-cov coverage reporting
- [ ] Parallel-safe test execution (future)

## Phase 6 – Containerization & Deployment [ ]

- [ ] Create Dockerfile
- [ ] Create docker-compose (API + DB)
- [ ] Test local deployment
- [ ] Deploy to free cloud (Render / Railway / Fly.io)

## Phase 7 – CI/CD [ ]

- [x] Setup GitLab CI pipeline
- [x] Run tests in pipeline
- [x] Generate coverage report in CI
- [ ] Build Docker image in CI
- [ ] (Optional) Auto-deploy on main branch

## Phase 8 – Version Upgrades (Later) [ ]

- [ ] v2: User groups & door groups
- [ ] v3: Attribute-based access
- [ ] v4: Policy engine
- [ ] v5: Admin UI dashboard