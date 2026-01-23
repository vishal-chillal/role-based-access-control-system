# 🗺️ Project Roadmap

Evolution of Office Access Control System from v1 to v4, with planned features for each version.

---

## 📍 Current Status: v1 Complete ✅

**v1 - Pure RBAC** is production-ready with comprehensive testing and documentation.

---

## 🎯 Version Roadmap

### **v1 – Pure RBAC** ✅ COMPLETE

**Status**: Fully implemented and tested  
**Timeline**: Completed  
**Focus**: Establish foundational RBAC architecture

#### Features Implemented:
- ✅ User management (create, read, update, delete, status tracking)
- ✅ Role management (create, read, delete)
- ✅ Door management (create, read, delete)
- ✅ Access card management (create, read, update, delete)
- ✅ Role-to-door mappings (assign, revoke, list)
- ✅ Real-time access control checking
- ✅ User status management (active, inactive, terminated)
- ✅ Comprehensive error handling and validation
- ✅ Complete API documentation
- ✅ 90+ test coverage (unit + integration)
- ✅ Database migrations with Alembic
- ✅ Clean architecture (models, schemas, services)

#### Key Decisions:
- Simple 3-tier hierarchy: User → Role → Door
- Status-based access control (prevent inactive users)
- Card validity and user status checks
- Transactional database operations
- Comprehensive test fixtures and factories

---

### **v2 – RBAC + Groups** 📋 PLANNED

**Timeline**: Q2 2026  
**Focus**: Flexible group-based access management

#### Planned Features:
- [ ] **User Groups**: Group users by department, team, location
- [ ] **Door Groups**: Group doors by floor, area, access level
- [ ] **Group-Level Permissions**: Assign roles to user groups
- [ ] **Group Management API**: CRUD operations for groups
- [ ] **Batch Operations**: Grant access to multiple users/doors at once
- [ ] **Group Hierarchy**: Nested groups for organizational structure
- [ ] **Audit Logging**: Track all permission changes with timestamps
- [ ] **Export/Import**: Bulk user and permission management

#### Database Changes:
```sql
-- New tables
CREATE TABLE user_groups;
CREATE TABLE door_groups;
CREATE TABLE user_group_members;
CREATE TABLE role_group_mappings;
CREATE TABLE audit_logs;

-- New columns
ALTER TABLE users ADD group_id;
ALTER TABLE doors ADD floor_group_id;
```

#### API Additions:
- `POST /api/v2/groups/users/` - Create user group
- `POST /api/v2/groups/doors/` - Create door group
- `POST /api/v2/groups/users/{group_id}/members/` - Add user to group
- `PATCH /api/v2/audit/` - View access logs

#### Migration Path from v1:
- Automatic single-user groups creation for backward compatibility
- v1 API endpoints remain available during transition
- Gradual migration guide for existing deployments

---

### **v3 – RBAC + ABAC** 📋 PLANNED

**Timeline**: Q3-Q4 2026  
**Focus**: Attribute-based access control

#### Planned Features:
- [ ] **Attributes**: Department, floor, access level, clearance, time window
- [ ] **Attribute Policies**: Define access rules based on attributes
- [ ] **Time-Based Access**: Restrict access by time of day, day of week
- [ ] **Dynamic Attributes**: Update attributes without reassigning roles
- [ ] **Policy Evaluation Engine**: Complex rule evaluation
- [ ] **Conditional Access**: Multi-factor conditions for access
- [ ] **Rule Builder UI**: Visual policy creation (admin interface)
- [ ] **Access History**: Track who accessed where and when

#### Example Policies:
```
Policy 1: Finance employees can access Finance Room during 9-5 on weekdays
Policy 2: Contractors can only access common areas (lobby, bathrooms)
Policy 3: HR can access all floors except server room
Policy 4: Interns need manager approval for restricted areas
```

#### Database Changes:
```sql
-- New tables
CREATE TABLE attributes;
CREATE TABLE attribute_values;
CREATE TABLE policies;
CREATE TABLE policy_rules;
CREATE TABLE access_history;

-- New columns
ALTER TABLE users ADD attributes JSONB;
ALTER TABLE roles ADD attribute_filters JSONB;
```

#### API Structure:
```
/api/v3/attributes/        -- Manage attributes
/api/v3/policies/          -- Define access policies
/api/v3/policies/evaluate/ -- Test policy rules
/api/v3/history/           -- Access logs and analytics
```

---

### **v4 – Policy Engine** 📋 PLANNED

**Timeline**: Q1 2027  
**Focus**: Centralized, extensible policy evaluation

#### Planned Features:
- [ ] **Unified Policy Engine**: Single evaluation point for all access decisions
- [ ] **Custom Rules**: DSL (Domain Specific Language) for complex rules
- [ ] **Policy Versioning**: Rollback and A/B testing for policies
- [ ] **Performance Optimization**: Caching and pre-computed rules
- [ ] **External Integration**: LDAP/AD sync, HR system integration
- [ ] **Real-time Notifications**: Alert on suspicious access patterns
- [ ] **Analytics Dashboard**: Usage patterns, security insights
- [ ] **Machine Learning**: Anomaly detection for suspicious access
- [ ] **Multi-tenant Support**: Manage multiple offices/organizations
- [ ] **API Rate Limiting**: Protect against abuse
- [ ] **Authentication**: JWT or OAuth2 integration

#### Architecture:
```
Request → Policy Engine → Attribute Resolver → Rule Evaluator → Decision
                              ↓
                        Cache Layer
                              ↓
                        Audit Log
                              ↓
                        Notification Service
```

#### API Structure:
```
/api/v4/policies/          -- Advanced policy management
/api/v4/rules/             -- Custom rule definitions
/api/v4/evaluate/          -- Policy evaluation service
/api/v4/analytics/         -- Usage and security analytics
/api/v4/integrations/      -- External system connectors
/api/v4/audit/             -- Complete audit trail
```

#### New Capabilities:
- Parallel policy evaluation for performance
- Custom rule syntax support
- Policy testing framework
- Real-time alerts and notifications
- Integration with SIEM systems

---

## 🔄 Upgrade Path

### v1 → v2
- Add user and door groups
- Create default groups for existing data
- Keep v1 API available for backward compatibility
- Migration time: 2-4 weeks

### v2 → v3
- Introduce attributes system
- Migrate policies to attribute-based rules
- Enable time-based access
- Migration time: 4-6 weeks

### v3 → v4
- Implement unified policy engine
- Migrate all rules to policy engine
- Add external integrations
- Migration time: 6-8 weeks

---

## 📊 Feature Matrix

| Feature | v1 | v2 | v3 | v4 |
|---------|:--:|:--:|:--:|:--:|
| Basic RBAC | ✅ | ✅ | ✅ | ✅ |
| User/Role/Door Management | ✅ | ✅ | ✅ | ✅ |
| Access Cards | ✅ | ✅ | ✅ | ✅ |
| User Groups | ❌ | ✅ | ✅ | ✅ |
| Door Groups | ❌ | ✅ | ✅ | ✅ |
| Batch Operations | ❌ | ✅ | ✅ | ✅ |
| Attributes | ❌ | ❌ | ✅ | ✅ |
| Time-Based Access | ❌ | ❌ | ✅ | ✅ |
| Policy Engine | ❌ | ❌ | ❌ | ✅ |
| Audit Logging | ❌ | ✅ | ✅ | ✅ |
| Real-time Alerts | ❌ | ❌ | ✅ | ✅ |
| Analytics | ❌ | ❌ | ❌ | ✅ |
| External Integration | ❌ | ❌ | ❌ | ✅ |
| Multi-tenant | ❌ | ❌ | ❌ | ✅ |

---

## 🎯 Design Principles (All Versions)

1. **Backward Compatibility**: Each version maintains previous API
2. **Database Migrations**: Automatic schema evolution
3. **Testing**: 90%+ coverage maintained
4. **Documentation**: Always up-to-date
5. **Performance**: Access checks < 100ms
6. **Security**: No breaking security changes
7. **Clean Code**: Following best practices

---

## 📅 Timeline Estimate

| Version | Start | Duration | End |
|---------|-------|----------|-----|
| v1 | ✅ Done | Completed | Jan 2026 |
| v2 | Q2 2026 | 2-3 months | Q2 2026 |
| v3 | Q3 2026 | 3-4 months | Q4 2026 |
| v4 | Q1 2027 | 4-6 months | Q2 2027 |

---

## 🚀 How to Contribute

Each version has specific areas for contribution:

### v2 Opportunities
- User group management implementation
- Door group management
- Batch operation APIs
- Audit logging system

### v3 Opportunities
- Attribute system design
- Policy evaluation engine
- Time-based access control
- Analytics dashboard

### v4 Opportunities
- Policy engine optimization
- External integrations
- Machine learning components
- Real-time notifications

See [CONTRIBUTING.md](../CONTRIBUTING.md) for contribution guidelines.

---

## 📝 References

- [ARCHITECTURE.md](ARCHITECTURE.md) - v1 System design
- [v1-api-endpoints.md](v1-api-endpoints.md) - v1 API reference
- [v1-db-schema.md](v1-db-schema.md) - v1 Database schema

---

**Last Updated**: January 2026  
**Next Review**: Q2 2026
