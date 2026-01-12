# Identify Missing Transactions

This script compares transaction records from two CSV files (database and vendor) and identifies transactions that exist in one file but not the other.

## Using with VS Code Dev Containers

This repository is configured to run in a VS Code Dev Container, which provides a consistent Python development environment with all dependencies pre-installed.

### Prerequisites

1. **Install Docker Desktop**
   - Download and install [Docker Desktop](https://www.docker.com/products/docker-desktop)
   - Ensure Docker is running before proceeding

2. **Install VS Code**
   - Download and install [Visual Studio Code](https://code.visualstudio.com/)

3. **Install Dev Containers Extension**
   - Open VS Code
   - Go to Extensions (View → Extensions or `Cmd+Shift+X`)
   - Search for "Dev Containers" (by Microsoft)
   - Click Install

### Opening the Project in a Dev Container

1. **Clone this repository** (if you haven't already):

   ```bash
   git clone <repository-url>
   cd identify-missing-transactions
   ```

2. **Open in VS Code**:

   ```bash
   code .
   ```

3. **Reopen in Container**:
   - VS Code should detect the devcontainer configuration and show a notification: "Folder contains a Dev Container configuration file"
   - Click **"Reopen in Container"**

   Alternatively, you can manually trigger this:
   - Press `Cmd+Shift+P` (macOS) or `Ctrl+Shift+P` (Windows/Linux)
   - Type and select: **"Dev Containers: Reopen in Container"**

4. **Wait for the container to build**:
   - The first time will take a few minutes as it downloads the Python image and installs dependencies
   - Subsequent starts will be much faster

### Rebuilding the Container

If you make changes to the `.devcontainer/devcontainer.json` file or need to rebuild:

1. Press `Cmd+Shift+P` (macOS) or `Ctrl+Shift+P` (Windows/Linux)
2. Type and select: **"Dev Containers: Rebuild and Reopen in Container"**
3. Wait for the rebuild to complete

Alternatively, you can:

- Select **"Dev Containers: Rebuild Container"** to rebuild without closing the window

### Opening a Terminal

Once the container is running:

1. **Open a terminal window**:
   - Go to `Terminal → New Terminal` in the menu
   - Or press `` Ctrl+` `` (backtick)
   - Or press `Cmd+Shift+P` and select "Terminal: Create New Terminal"

2. You should see a terminal prompt inside the container (typically as `root`)

### Running the Script

Once you have a terminal open inside the container:

1. **Run with default settings**:

   ```bash
   python main.py
   ```

2. **View all available options**:

   ```bash
   python main.py --help
   ```

3. **Example with custom files**:

   ```bash
   python main.py --database-file data/database-transactions.csv --vendor-file data/vendor-transactions.csv
   ```

4. **Generate vendor transactions with appended database IDs**:

   ```bash
   python main.py --append-database-ids
   ```

## Script Usage

### Command Line Arguments

```bash
python main.py [OPTIONS]
```

#### Database File Options

- `--database-file` - Path to database transactions CSV file (default: `data/database-transactions.csv`)
- `--database-transaction-id-column` - Column name for transaction IDs (default: `cctranid`)
- `--database-record-id-column` - Column name for record IDs (default: `rcptid`)

#### Vendor File Options

- `--vendor-file` - Path to vendor transactions CSV file (default: `data/vendor-transactions.csv`)
- `--vendor-transaction-id-column` - Column name for transaction IDs (default: `transaction_id`)

#### Output File Options

- `--missing-database-file` - Output path for missing database transactions (default: `data/missing-database-transactions.csv`)
- `--missing-vendor-file` - Output path for missing vendor transactions (default: `data/missing-vendor-transactions.csv`)
- `--vendor-with-database-ids-file` - Output path for vendor transactions with appended database IDs (default: `data/vendor-transactions-with-appended-database-ids.csv`)
- `--append-database-ids` - Flag to generate vendor transactions with appended database record IDs

### Examples

**Basic usage with defaults:**

```bash
python main.py
```

**Custom file paths:**

```bash
python main.py \
    --database-file data/db.csv \
    --vendor-file data/vendor.csv \
    --missing-database-file output/missing-db.csv \
    --missing-vendor-file output/missing-vendor.csv
```

**With database ID appending:**

```bash
python main.py --append-database-ids
```

## Output Files

The script generates the following output files:

1. **Missing Database Transactions**: Transactions that exist in the database file but not in the vendor file
2. **Missing Vendor Transactions**: Transactions that exist in the vendor file but not in the database file
3. **Vendor with Database IDs** (optional): Vendor transactions with appended database record IDs when `--append-database-ids` is used

## CSV File Format

Both input CSV files should have:

- A header row with column names
- A column containing transaction IDs for matching
- (Database file only) A column containing record IDs for optional ID appending

## Troubleshooting

### Dev Container Issues

**Container won't start:**

- Ensure Docker Desktop is running
- Check Docker Desktop for any error messages
- Try: Dev Containers: Rebuild Container

**Extensions not loading:**

- The container installs Python and Pylance extensions automatically
- If they don't appear, try rebuilding the container

**Changes not taking effect:**

- Rebuild the container: `Cmd+Shift+P` → "Dev Containers: Rebuild and Reopen in Container"

### Script Issues

**File not found errors:**

- Ensure your CSV files are in the correct location (default: `data/` directory)
- Use absolute paths or paths relative to the project root

**Column not found errors:**

- Verify the column names in your CSV files
- Use the appropriate `--*-column` arguments to specify correct column names

## Exiting the Dev Container

To return to your local environment:

1. Press `Cmd+Shift+P` (macOS) or `Ctrl+Shift+P` (Windows/Linux)
2. Type and select: **"Dev Containers: Reopen Folder Locally"**
