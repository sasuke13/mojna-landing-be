import argparse
import getpass
import sys

from sqlalchemy.orm import sessionmaker

from src.models.admin_user import AdminUser
from src.utils.db import sync_engine
from src.utils.security import hash_password

SessionLocal = sessionmaker(bind=sync_engine, autoflush=False, autocommit=False)


def create_admin(username: str, password: str, *, superuser: bool = True) -> None:
    with SessionLocal() as session:
        if AdminUser.get_by_username(session, username):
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
        print(f"Admin user '{username}' created.")


def main() -> None:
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
        print("Passwords do not match.")
        sys.exit(1)
    if len(password) < 8:
        print("Password must be at least 8 characters.")
        sys.exit(1)

    create_admin(args.username, password, superuser=args.superuser)


if __name__ == "__main__":
    main()
