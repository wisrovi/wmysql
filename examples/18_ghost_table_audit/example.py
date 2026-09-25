"""Enterprise Forensic Automation & Ghost Table Audit Example for WMySQL.

Demonstrates:
1. Defining Pydantic models inheriting from `ForensicModel`.
2. Multi-table registration with WMysql.
3. Automatic ghost audit table (`_forensic_audit_log`) management.
4. Mutation tracking for INSERT, UPDATE, and DELETE operations.
"""

from typing import Optional
from pydantic import BaseModel
from wmysql import ForensicModel, WMysql


class User(ForensicModel):
    """User entity with forensic metadata."""

    id: Optional[int] = None
    username: str
    email: str


class Order(ForensicModel):
    """Order entity with forensic metadata."""

    id: Optional[int] = None
    total: float
    status_code: str


def main():
    print("=== WMySQL Enterprise Forensic Automation Example ===")

    # Database configuration
    db_config = {
        "host": "localhost",
        "user": "root",
        "password": "password",
        "database": "test_db",
    }

    # Initialize WMysql with multi-table support and forensic mode enabled
    app = WMysql(models=[User, Order], db_config=db_config, forensic=True)

    print(f"Registered User repository table: {app.user.table_name}")
    print(f"Registered Order repository table: {app.order.table_name}")
    print(f"Forensic mode active for User: {app.user.forensic}")

    print("=== Example completed successfully ===")


if __name__ == "__main__":
    main()
