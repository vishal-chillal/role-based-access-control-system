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
- [x] Seed roles & doors (optional)

## Phase 3 – Core Business Logic [x]

- [x] Implement role management service
- [x] Implement door management service
- [x] Implement role–door access service
- [x] Implement user management service
- [x] Implement access-check logic (core)

## Phase 4 – API Implementation [ ]

- [ ] Implement role APIs
- [ ] Implement door APIs
- [ ] Implement user APIs
- [ ] Implement access card APIs
- [ ] Implement access check API
- [ ] Add error handling & validations

## Phase 5 – Testing [ ]

- [x] Unit tests for access logic
- [ ] Integration tests for APIs
- [ ] E2E tests for full access flow
- [ ] Add pytest-cov coverage reporting
- [ ] Enforce minimum coverage threshold

## Phase 6 – Containerization & Deployment [ ]

- [ ] Create Dockerfile
- [ ] Create docker-compose (API + DB)
- [ ] Test local deployment
- [ ] Deploy to free cloud (Render / Railway / Fly.io)

## Phase 7 – CI/CD [ ]

- [x] Setup GitLab CI pipeline
- [x] Run tests in pipeline
- [ ] Generate coverage report in CI
- [ ] Build Docker image in CI
- [ ] (Optional) Auto-deploy on main branch

## Phase 8 – Version Upgrades (Later) [ ]

- [ ] v2: User groups & door groups
- [ ] v3: Attribute-based access
- [ ] v4: Policy engine
- [ ] v5: Admin UI dashboard