from uuid import UUID

from starlette.requests import Request
from starlette.responses import Response
from starlette_admin.auth import AdminConfig, AdminUser as AdminUserInfo, AuthProvider
from starlette_admin.exceptions import LoginFailed

from src.models.admin_user import AdminUser
from src.utils.security import verify_password


class AdminAuthProvider(AuthProvider):
    async def login(
        self,
        username: str,
        password: str,
        remember_me: bool,
        request: Request,
        response: Response,
    ) -> Response:
        session = request.state.session
        user = AdminUser.get_by_username(session, username)

        if (
            not user
            or not user.is_active
            or not verify_password(password, user.password_hash)
        ):
            raise LoginFailed("Invalid username or password")

        request.session.update({"admin_user_id": str(user.id)})
        return response

    async def is_authenticated(self, request: Request) -> bool:
        admin_user_id = request.session.get("admin_user_id")
        if not admin_user_id:
            return False

        session = request.state.session
        user = AdminUser.get_by_id(session, UUID(admin_user_id))
        if not user or not user.is_active:
            return False

        request.state.admin_user = user
        return True

    def get_admin_config(self, request: Request) -> AdminConfig:
        user = request.state.admin_user
        return AdminConfig(app_title=f"Mojna Admin — {user.username}")

    def get_admin_user(self, request: Request) -> AdminUserInfo:
        user = request.state.admin_user
        return AdminUserInfo(username=user.username)

    async def logout(self, request: Request, response: Response) -> Response:
        request.session.clear()
        return response
