import argparse
import getpass
import sys

import structlog
from sqlalchemy.orm import sessionmaker

from src.models.admin_user import AdminUser
from src.utils.db import sync_engine
from src.utils.logging import configure_logging
from src.utils.security import hash_password

logger = structlog.get_logger(__name__)

SessionLocal = sessionmaker(bind=sync_engine, autoflush=False, autocommit=False)


def create_admin(username: str, password: str, *, superuser: bool = True) -> None:
    with SessionLocal() as session:
        if AdminUser.get_by_username(session, username):
            logger.warning(
                "admin_user_creation_failed",
                username=username,
                reason="already_exists",
            )
            print(f"Admin user '{username}' already exists.")
            sys.exit(1)

        session.add(
            AdminUser(
                username=username,
                password_hash=hash_password(password),
                is_active=True,
                is_superuser=superuser,
            )
        )
        session.commit()
        logger.info(
            "admin_user_created",
            username=username,
            superuser=superuser,
        )
        print(f"Admin user '{username}' created.")


def main() -> None:
    configure_logging()
    parser = argparse.ArgumentParser(
        description="Create an admin user for the admin panel."
    )
    parser.add_argument("--username", required=True)
    parser.add_argument("--superuser", action="store_true", default=True)
    parser.add_argument("--no-superuser", action="store_false", dest="superuser")
    args = parser.parse_args()

    password = getpass.getpass("Password: ")
    password_confirm = getpass.getpass("Confirm password: ")
    if password != password_confirm:
        logger.warning(
            "admin_user_creation_failed",
            username=args.username,
            reason="password_mismatch",
        )
        print("Passwords do not match.")
        sys.exit(1)
    if len(password) < 8:
        logger.warning(
            "admin_user_creation_failed",
            username=args.username,
            reason="password_too_short",
        )
        print("Password must be at least 8 characters.")
        sys.exit(1)

    create_admin(args.username, password, superuser=args.superuser)


if __name__ == "__main__":
    main()
