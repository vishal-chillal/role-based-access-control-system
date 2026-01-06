# End-to-End TODO List (Versioned & Practical)

## Phase 0 – Planning [x]

- [x] Problem statement
- [x] Scope definition (v1 RBAC)
- [x] DB schema & access flow
- [x] API endpoint design

## Phase 1 – Project Skeleton [ ]

- [x] Create virtual environment (local only)
- [ ] Create FastAPI app skeleton
- [ ] Define folder structure (api, services, models, db)
- [ ] Add Pydantic request/response models
- [ ] Add basic health check endpoint
- [ ] Add config management (env variables)

## Phase 2 – Database Layer [ ]

- [ ] Setup SQLAlchemy models
- [ ] Setup DB session & engine
- [ ] Add Alembic migrations
- [ ] Create initial migration for v1 schema
- [ ] Seed roles & doors (optional)

## Phase 3 – Core Business Logic [ ]

- [ ] Implement role management service
- [ ] Implement door management service
- [ ] Implement role–door access service
- [ ] Implement user management service
- [ ] Implement access-check logic (core)

## Phase 4 – API Implementation [ ]

- [ ] Implement role APIs
- [ ] Implement door APIs
- [ ] Implement user APIs
- [ ] Implement access card APIs
- [ ] Implement access check API
- [ ] Add error handling & validations

## Phase 5 – Testing [ ]

- [ ] Unit tests for access logic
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

- [ ] Setup GitLab CI pipeline
- [ ] Run tests in pipeline
- [ ] Generate coverage report in CI
- [ ] Build Docker image in CI
- [ ] (Optional) Auto-deploy on main branch

## Phase 8 – Version Upgrades (Later) [ ]

- [ ] v2: User groups & door groups
- [ ] v3: Attribute-based access
- [ ] v4: Policy engine
- [ ] v5: Admin UI dashboard