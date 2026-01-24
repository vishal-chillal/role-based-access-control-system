"""
Seed initial roles and doors for the RBAC system.
"""

from app.db.session import SessionLocal
from app.models.door import Door
from app.models.role import Role


def seed_roles(db):
    """Seed initial roles into the database."""
    roles = [
        Role(name="Admin", description="Administrator with full access"),
        Role(name="HR", description="Human Resources with limited access"),
        Role(name="Employee", description="Regular employee with basic access"),
        Role(name="Intern", description="Intern with minimal access"),
        Role(name="Contractor", description="Contractor with specific access"),
        # Role(name="Guest", description="Guest with temporary access")
    ]

    # add roles to the database
    for role_data in roles:
        if not db.query(Role).filter(Role.name == role_data.name).first():
            db.add(role_data)


def seed_doors(db):
    """Seed initial doors into the database."""
    doors = [
        Door(name="Main Gate", floor=1),
        Door(name="Back Gate", floor=1),
        Door(name="HR Room", floor=1),
        Door(name="Coffee Room", floor=1),
        Door(name="Admin Room", floor=1),
        Door(name="Main Gate", floor=2),
        Door(name="Back Gate", floor=2),
        Door(name="Terrace Gate", floor=2),
        Door(name="Finance Room", floor=2, is_restricted=True),
        Door(name="Server Room", floor=2, is_restricted=True),
    ]

    # add doors to the database
    for door_data in doors:
        if (
            not db.query(Door)
            .filter(Door.name == door_data.name, Door.floor == door_data.floor)
            .first()
        ):
            db.add(door_data)


def main():
    """Main function to seed roles and doors."""
    db = SessionLocal()
    try:
        seed_roles(db)
        seed_doors(db)
        db.commit()
        print("✅ Seed data inserted successfully")
    except Exception as e:
        db.rollback()
        print(f"Error seeding data: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
