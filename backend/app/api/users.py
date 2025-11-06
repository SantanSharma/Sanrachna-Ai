from fastapi import APIRouter, Depends
from app.api.dependencies import get_current_user
from app.models.models import User
from app.schemas.schemas import UserProfile, AppSchema

router = APIRouter(tags=["User"])


@router.get("/me", response_model=UserProfile)
def get_profile(current_user: User = Depends(get_current_user)):
    """Get current user profile with roles and applications."""
    roles = [role.roleName for role in current_user.roles]
    apps = [
        AppSchema(
            id=app.appId,
            key=app.appKey,
            name=app.appName
        )
        for app in current_user.applications
    ]
    
    return UserProfile(
        id=current_user.userId,
        name=current_user.userName,
        email=current_user.userEmail,
        roles=roles,
        apps=apps
    )
