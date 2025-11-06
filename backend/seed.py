"""
Seed script to populate initial data:
- Default roles (ADMIN, USER)
- Sample applications (CRM, Analytics, Billing)
- Test users with different access levels
"""
import sys
import os
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from sqlalchemy.orm import Session
from app.db.database import SessionLocal, engine
from app.models.models import User, Role, Application, Base
from app.core.security import hash_password


def seed_database():
    """Seed the database with initial data."""
    db: Session = SessionLocal()
    
    try:
        print("Starting database seeding...")
        
        # Create tables if they don't exist
        Base.metadata.create_all(bind=engine)
        
        # Seed Roles
        print("Seeding roles...")
        roles_data = ["ADMIN", "USER", "MANAGER"]
        roles = {}
        
        for role_name in roles_data:
            existing_role = db.query(Role).filter(Role.roleName == role_name).first()
            if not existing_role:
                role = Role(roleName=role_name)
                db.add(role)
                db.flush()
                roles[role_name] = role
                print(f"  ✓ Created role: {role_name}")
            else:
                roles[role_name] = existing_role
                print(f"  - Role already exists: {role_name}")
        
        db.commit()
        
        # Seed Applications
        print("\nSeeding applications...")
        apps_data = [
            {"key": "crm", "name": "Customer Relationship Management"},
            {"key": "analytics", "name": "Analytics Dashboard"},
            {"key": "billing", "name": "Billing & Invoicing"},
            {"key": "hr", "name": "Human Resources"},
            {"key": "inventory", "name": "Inventory Management"}
        ]
        apps = {}
        
        for app_data in apps_data:
            existing_app = db.query(Application).filter(Application.appKey == app_data["key"]).first()
            if not existing_app:
                app = Application(appKey=app_data["key"], appName=app_data["name"])
                db.add(app)
                db.flush()
                apps[app_data["key"]] = app
                print(f"  ✓ Created application: {app_data['name']}")
            else:
                apps[app_data["key"]] = existing_app
                print(f"  - Application already exists: {app_data['name']}")
        
        db.commit()
        
        # Seed Test Users
        print("\nSeeding test users...")
        users_data = [
            {
                "name": "Admin User",
                "email": "admin@example.com",
                "password": "Admin@123",
                "roles": ["ADMIN", "USER"],
                "apps": ["crm", "analytics", "billing", "hr", "inventory"]
            },
            {
                "name": "John Manager",
                "email": "manager@example.com",
                "password": "Manager@123",
                "roles": ["MANAGER", "USER"],
                "apps": ["crm", "analytics", "hr"]
            },
            {
                "name": "Alice Smith",
                "email": "alice@example.com",
                "password": "Alice@123",
                "roles": ["USER"],
                "apps": ["crm", "analytics"]
            },
            {
                "name": "Bob Johnson",
                "email": "bob@example.com",
                "password": "Bob@123456",
                "roles": ["USER"],
                "apps": ["billing", "inventory"]
            }
        ]
        
        for user_data in users_data:
            existing_user = db.query(User).filter(User.userEmail == user_data["email"]).first()
            if not existing_user:
                user = User(
                    userName=user_data["name"],
                    userEmail=user_data["email"],
                    passwordHash=hash_password(user_data["password"]),
                    isActive=True
                )
                db.add(user)
                db.flush()
                
                # Assign roles
                for role_name in user_data["roles"]:
                    if role_name in roles:
                        user.roles.append(roles[role_name])
                
                # Assign applications
                for app_key in user_data["apps"]:
                    if app_key in apps:
                        user.applications.append(apps[app_key])
                
                db.commit()
                print(f"  ✓ Created user: {user_data['email']} (password: {user_data['password']})")
            else:
                print(f"  - User already exists: {user_data['email']}")
        
        print("\n✅ Database seeding completed successfully!")
        print("\nTest Credentials:")
        print("─" * 60)
        for user_data in users_data:
            print(f"Email: {user_data['email']:<30} Password: {user_data['password']}")
        print("─" * 60)
        
    except Exception as e:
        print(f"\n❌ Error seeding database: {str(e)}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
