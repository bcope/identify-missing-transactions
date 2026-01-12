"""
Identify Missing Transactions

This script compares transaction records from two CSV files (database and vendor)
and identifies transactions that exist in one file but not the other.

Usage Examples:
    # Use all default values
    python main.py

    # Override database file path
    python main.py --database-file path/to/db-transactions.csv

    # Override vendor file path and transaction ID column
    python main.py --vendor-file path/to/vendor.csv --vendor-transaction-id-column txn_id

    # Customize output file locations
    python main.py --missing-database-file output/missing-db.csv --missing-vendor-file output/missing-vendor.csv

    # Generate vendor transactions with appended database record IDs
    python main.py --append-database-ids

    # Full custom example
    python main.py \
        --database-file data/db.csv \
        --database-transaction-id-column transaction_id \
        --database-record-id-column record_id \
        --vendor-file data/vendor.csv \
        --vendor-transaction-id-column txn_id \
        --missing-database-file output/missing-db.csv \
        --missing-vendor-file output/missing-vendor.csv \
        --vendor-with-database-ids-file output/vendor-with-ids.csv \
        --append-database-ids

    # Show help
    python main.py --help

Output:
    - Missing database transactions: Transactions in database but not in vendor
    - Missing vendor transactions: Transactions in vendor but not in database
    - Vendor with database IDs (optional): Vendor transactions with appended database record IDs
"""

import argparse
import csv
from typing import Set

DEFAULT_DATABASE_TRANSACTION_FILE_PATH: str = "data/database-transactions.csv"
DEFAULT_DATABASE_TRANSACTION_ID_COLUMN: str = "cctranid"
DEFAULT_DATABASE_RECORD_ID_COLUMN: str = "rcptid"

DEFAULT_VENDOR_TRANSACTION_FILE_PATH: str = "data/vendor-transactions.csv"
DEFAULT_VENDOR_TRANSACTION_ID_COLUMN: str = "transaction_id"

DEFAULT_MISSING_DATABASE_TRANSACTION_FILE_PATH: str = (
    "data/missing-database-transactions.csv"
)
DEFAULT_MISSING_VENDOR_TRANSACTION_FILE_PATH: str = (
    "data/missing-vendor-transactions.csv"
)

DEFAULT_VENDOR_TRANSACTION_WITH_APPENDED_DATABASE_ID_FILE_PATH: str = (
    "data/vendor-transactions-with-appended-database-ids.csv"
)


def parse_arguments():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Identify missing transactions between database and vendor files."
    )

    # Database transaction file arguments
    parser.add_argument(
        "--database-file",
        default=DEFAULT_DATABASE_TRANSACTION_FILE_PATH,
        help=f"Path to database transactions CSV file (default: {DEFAULT_DATABASE_TRANSACTION_FILE_PATH})",
    )
    parser.add_argument(
        "--database-transaction-id-column",
        default=DEFAULT_DATABASE_TRANSACTION_ID_COLUMN,
        help=f"Column name for database transaction ID (default: {DEFAULT_DATABASE_TRANSACTION_ID_COLUMN})",
    )
    parser.add_argument(
        "--database-record-id-column",
        default=DEFAULT_DATABASE_RECORD_ID_COLUMN,
        help=f"Column name for database record ID (default: {DEFAULT_DATABASE_RECORD_ID_COLUMN})",
    )

    # Vendor transaction file arguments
    parser.add_argument(
        "--vendor-file",
        default=DEFAULT_VENDOR_TRANSACTION_FILE_PATH,
        help=f"Path to vendor transactions CSV file (default: {DEFAULT_VENDOR_TRANSACTION_FILE_PATH})",
    )
    parser.add_argument(
        "--vendor-transaction-id-column",
        default=DEFAULT_VENDOR_TRANSACTION_ID_COLUMN,
        help=f"Column name for vendor transaction ID (default: {DEFAULT_VENDOR_TRANSACTION_ID_COLUMN})",
    )

    # Output file arguments
    parser.add_argument(
        "--missing-database-file",
        default=DEFAULT_MISSING_DATABASE_TRANSACTION_FILE_PATH,
        help=f"Path to output missing database transactions (default: {DEFAULT_MISSING_DATABASE_TRANSACTION_FILE_PATH})",
    )
    parser.add_argument(
        "--missing-vendor-file",
        default=DEFAULT_MISSING_VENDOR_TRANSACTION_FILE_PATH,
        help=f"Path to output missing vendor transactions (default: {DEFAULT_MISSING_VENDOR_TRANSACTION_FILE_PATH})",
    )
    parser.add_argument(
        "--vendor-with-database-ids-file",
        default=DEFAULT_VENDOR_TRANSACTION_WITH_APPENDED_DATABASE_ID_FILE_PATH,
        help=f"Path to output vendor transactions with appended database IDs (default: {DEFAULT_VENDOR_TRANSACTION_WITH_APPENDED_DATABASE_ID_FILE_PATH})",
    )
    parser.add_argument(
        "--append-database-ids",
        action="store_true",
        help="Generate file with vendor transactions with appended database IDs",
    )

    return parser.parse_args()


def read_database_transactions(
    file_path: str, transaction_id_column: str, record_id_column: str
) -> tuple[dict[str, dict], Set[str]]:
    """
    Read database transactions from CSV file.

    Returns:
        - Dictionary mapping transaction IDs to full row data
        - Set of transaction IDs
    """
    transactions = {}
    transaction_ids = set()

    with open(file_path, "r", newline="", encoding="utf-8") as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            transaction_id = row.get(transaction_id_column, "").strip()
            if transaction_id:
                transactions[transaction_id] = row
                transaction_ids.add(transaction_id)

    return transactions, transaction_ids


def read_vendor_transactions(
    file_path: str, transaction_id_column: str
) -> tuple[dict[str, dict], Set[str]]:
    """
    Read vendor transactions from CSV file.

    Returns:
        - Dictionary mapping transaction IDs to full row data
        - Set of transaction IDs
    """
    transactions = {}
    transaction_ids = set()

    with open(file_path, "r", newline="", encoding="utf-8") as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            transaction_id = row.get(transaction_id_column, "").strip()
            if transaction_id:
                transactions[transaction_id] = row
                transaction_ids.add(transaction_id)

    return transactions, transaction_ids


def write_missing_transactions(
    file_path: str, transactions: dict[str, dict], missing_ids: Set[str]
) -> None:
    """Write missing transactions to CSV file."""
    if not missing_ids:
        print(f"No missing transactions to write to {file_path}")
        return

    # Get fieldnames from first transaction
    first_id = next(iter(missing_ids))
    fieldnames = list(transactions[first_id].keys())

    with open(file_path, "w", newline="", encoding="utf-8") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()

        for transaction_id in sorted(missing_ids):
            writer.writerow(transactions[transaction_id])

    print(f"Wrote {len(missing_ids)} missing transactions to {file_path}")


def write_vendor_with_appended_ids(
    file_path: str,
    vendor_transactions: dict[str, dict],
    database_transactions: dict[str, dict],
    database_record_id_column: str,
) -> None:
    """Write vendor transactions with appended database record IDs."""
    if not vendor_transactions:
        print(f"No vendor transactions to write to {file_path}")
        return

    # Get fieldnames from first vendor transaction and add database record ID column
    first_id = next(iter(vendor_transactions.keys()))
    fieldnames = list(vendor_transactions[first_id].keys())

    # Add database record ID column if not already present
    if database_record_id_column in fieldnames:
        appended_column = f"{database_record_id_column}_appended"
        print(
            f"Warning: {database_record_id_column} already exists in vendor transactions. It will be appended with alternative name: {appended_column}"
        )
    else:
        appended_column = database_record_id_column
    fieldnames.append(appended_column)

    with open(file_path, "w", newline="", encoding="utf-8") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()

        for transaction_id, vendor_row in vendor_transactions.items():
            # Create a copy of the vendor row
            output_row = vendor_row.copy()

            # Append database record ID if transaction exists in database
            if transaction_id in database_transactions:
                database_row = database_transactions[transaction_id]
                output_row[appended_column] = database_row.get(
                    database_record_id_column, ""
                )
            else:
                output_row[appended_column] = ""

            writer.writerow(output_row)

    print(
        f"Wrote {len(vendor_transactions)} vendor transactions with appended database IDs to {file_path}"
    )


def main():
    """Main function to identify missing transactions."""
    args = parse_arguments()

    print("Reading database transactions...")
    database_transactions, database_ids = read_database_transactions(
        args.database_file,
        args.database_transaction_id_column,
        args.database_record_id_column,
    )
    print(f"Found {len(database_ids)} database transactions")

    print("\nReading vendor transactions...")
    vendor_transactions, vendor_ids = read_vendor_transactions(
        args.vendor_file, args.vendor_transaction_id_column
    )
    print(f"Found {len(vendor_ids)} vendor transactions")

    # Find missing transactions
    print("\nIdentifying missing transactions...")
    missing_in_vendor = database_ids - vendor_ids
    missing_in_database = vendor_ids - database_ids

    print(f"Transactions in database but not in vendor: {len(missing_in_vendor)}")
    print(f"Transactions in vendor but not in database: {len(missing_in_database)}")

    # Write missing database transactions
    print("\nWriting missing database transactions...")
    write_missing_transactions(
        args.missing_database_file, database_transactions, missing_in_vendor
    )

    # Write missing vendor transactions
    print("\nWriting missing vendor transactions...")
    write_missing_transactions(
        args.missing_vendor_file, vendor_transactions, missing_in_database
    )

    # Optionally write vendor transactions with appended database IDs
    if args.append_database_ids:
        print("\nWriting vendor transactions with appended database IDs...")
        write_vendor_with_appended_ids(
            args.vendor_with_database_ids_file,
            vendor_transactions,
            database_transactions,
            args.database_record_id_column,
        )

    print("\nDone!")


if __name__ == "__main__":
    main()
