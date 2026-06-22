from uuid import UUID

import structlog
from starlette.requests import Request
from starlette.responses import Response
from starlette_admin.auth import AdminConfig, AdminUser as AdminUserInfo, AuthProvider
from starlette_admin.exceptions import LoginFailed

from src.models.admin_user import AdminUser
from src.utils.http import get_client_ip
from src.utils.security import verify_password

logger = structlog.get_logger(__name__)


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
        client_ip = get_client_ip(request)

        if not user:
            logger.warning(
                "admin_login_failed",
                username=username,
                reason="unknown_user",
                client_ip=client_ip,
            )
            raise LoginFailed("Invalid username or password")

        if not user.is_active:
            logger.warning(
                "admin_login_failed",
                username=username,
                reason="inactive_user",
                client_ip=client_ip,
            )
            raise LoginFailed("Invalid username or password")

        if not verify_password(password, user.password_hash):
            logger.warning(
                "admin_login_failed",
                username=username,
                reason="invalid_password",
                client_ip=client_ip,
            )
            raise LoginFailed("Invalid username or password")

        request.session.update({"admin_user_id": str(user.id)})
        logger.info(
            "admin_login_succeeded",
            username=username,
            user_id=str(user.id),
            client_ip=client_ip,
            remember_me=remember_me,
        )
        return response

    async def is_authenticated(self, request: Request) -> bool:
        admin_user_id = request.session.get("admin_user_id")
        if not admin_user_id:
            return False

        session = request.state.session
        user = AdminUser.get_by_id(session, UUID(admin_user_id))
        if not user:
            logger.warning(
                "admin_session_invalid",
                reason="user_not_found",
                admin_user_id=admin_user_id,
                client_ip=get_client_ip(request),
            )
            return False

        if not user.is_active:
            logger.warning(
                "admin_session_invalid",
                reason="inactive_user",
                username=user.username,
                user_id=str(user.id),
                client_ip=get_client_ip(request),
            )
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
        user = getattr(request.state, "admin_user", None)
        if user is not None:
            logger.info(
                "admin_logout",
                username=user.username,
                user_id=str(user.id),
                client_ip=get_client_ip(request),
            )
        request.session.clear()
        return response
