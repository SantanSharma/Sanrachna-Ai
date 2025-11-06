from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey, Table, CHAR
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.database import Base


# Association table for User-Role many-to-many
user_role_table = Table(
    'tbl_user_role',
    Base.metadata,
    Column('userId', Integer, ForeignKey('tbl_users.userId', ondelete='CASCADE'), primary_key=True),
    Column('roleId', Integer, ForeignKey('tbl_role.roleId', ondelete='CASCADE'), primary_key=True)
)

# Association table for User-Application many-to-many
user_app_table = Table(
    'tbl_user_app',
    Base.metadata,
    Column('userId', Integer, ForeignKey('tbl_users.userId', ondelete='CASCADE'), primary_key=True),
    Column('appId', Integer, ForeignKey('tbl_applications.appId', ondelete='CASCADE'), primary_key=True)
)


class User(Base):
    __tablename__ = 'tbl_users'
    
    userId = Column(Integer, primary_key=True, autoincrement=True)
    userName = Column(String(120), nullable=False)
    userEmail = Column(String(255), nullable=False, unique=True, index=True)
    passwordHash = Column(String(255), nullable=True)  # Nullable for OAuth users
    oauthProvider = Column(String(50), nullable=True)  # 'google', 'github', etc.
    oauthId = Column(String(255), nullable=True)  # Provider-specific user ID
    isActive = Column(Boolean, nullable=False, default=True)
    createdAt = Column(DateTime, nullable=False, server_default=func.now())
    modifiedAt = Column(DateTime, nullable=False, server_default=func.now(), onupdate=func.now())
    
    # Relationships
    roles = relationship("Role", secondary=user_role_table, back_populates="users")
    applications = relationship("Application", secondary=user_app_table, back_populates="users")
    refresh_tokens = relationship("RefreshToken", back_populates="user", cascade="all, delete-orphan")


class Role(Base):
    __tablename__ = 'tbl_role'
    
    roleId = Column(Integer, primary_key=True, autoincrement=True)
    roleName = Column(String(64), nullable=False, unique=True)
    
    # Relationships
    users = relationship("User", secondary=user_role_table, back_populates="roles")


class Application(Base):
    __tablename__ = 'tbl_applications'
    
    appId = Column(Integer, primary_key=True, autoincrement=True)
    appKey = Column(String(64), nullable=False, unique=True)
    appName = Column(String(128), nullable=False)
    
    # Relationships
    users = relationship("User", secondary=user_app_table, back_populates="applications")


class RefreshToken(Base):
    __tablename__ = 'tbl_refresh_tokens'
    
    tokenId = Column(Integer, primary_key=True, autoincrement=True)
    userId = Column(Integer, ForeignKey('tbl_users.userId', ondelete='CASCADE'), nullable=False, index=True)
    tokenHash = Column(String(255), nullable=False)
    issuedAt = Column(DateTime, nullable=False, server_default=func.now())
    expiresAt = Column(DateTime, nullable=False, index=True)
    revoked = Column(Boolean, nullable=False, default=False)
    
    # Relationships
    user = relationship("User", back_populates="refresh_tokens")
