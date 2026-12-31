import re
from pathlib import Path
from sqlalchemy import create_engine, text
from app.sakiladb.data_converter import convert_and_prepare_data
from app.sakiladb.seeder import seed_sakila


_DELIMITER_RE = re.compile(r"^DELIMITER\s+(\S+)", re.IGNORECASE)

#The sakila database does not exist until that statement executes.
SERVER_URL = "mysql+pymysql://root:password@localhost:3306/"
# Only used if you have a separate data file to load after the schema exists.
SAKILA_URL = "mysql+pymysql://root:password@localhost:3306/sakila"

_SKIP_PREFIXES = (
    "CREATE PROCEDURE",
    "CREATE FUNCTION",
    "CREATE TRIGGER",
)

def parse_mysql_script(sql_text: str) -> list[str]:
    """Split a MySQL script into executable statements.

    Handles:
    - `--` line comments (full-line or trailing) and `#` line comments
    - `/* ... */` block comments, including multi-line
    - `DELIMITER <x>` directives (for stored procedures/triggers)
    - statements terminated by the active delimiter
    """
    statements: list[str] = []
    current_stmt: list[str] = []
    delimiter = ";"
    in_block_comment = False

    def flush() -> None:
        nonlocal current_stmt
        if current_stmt:
            stmt = "\n".join(current_stmt).strip()
            if stmt:
                statements.append(stmt)
            current_stmt = []

    def strip_inline_comment(line: str) -> str:
        
        """Remove a trailing `--` or `#` comment, respecting string literals."""
        in_single = False
        in_double = False
        i = 0
        n = len(line)
        while i < n:
            ch = line[i]
            if in_single:
                if ch == "'" and (i + 1 >= n or line[i + 1] != "'"):
                    in_single = False
                elif ch == "'" and i + 1 < n and line[i + 1] == "'":
                    i += 1
            elif in_double:
                if ch == '"' and (i + 1 >= n or line[i + 1] != '"'):
                    in_double = False
                elif ch == '"' and i + 1 < n and line[i + 1] == '"':
                    i += 1
            else:
                if ch == "'":
                    in_single = True
                elif ch == '"':
                    in_double = True
                elif ch == "#":  # noqa: SIM114
                    return line[:i]
                elif ch == "-" and i + 1 < n and line[i + 1] == "-" and (
                    i + 2 >= n or line[i + 2].isspace()
                ):
                    return line[:i]
            i += 1
        return line

    for raw_line in sql_text.splitlines():
        line = raw_line

        if in_block_comment:
            end = line.find("*/")
            if end == -1:
                continue
            line = line[end + 2:]
            in_block_comment = False
            if not line.strip():
                continue

        while True:
            stripped = line.lstrip()
            if not stripped.startswith("/*"):
                break
            end = stripped.find("*/")
            if end == -1:
                in_block_comment = True
                line = ""
                break
            line = stripped[end + 2:]

        if in_block_comment or not line.strip():
            continue

        line = strip_inline_comment(line)
        stripped = line.strip()
        if not stripped:
            continue

        m = _DELIMITER_RE.match(stripped)
        if m:
            flush()
            delimiter = m.group(1)
            continue

        current_stmt.append(line)
        if stripped.endswith(delimiter):
            last_line = current_stmt[-1].rstrip()
            current_stmt[-1] = last_line[: -len(delimiter)]
            flush()

    flush()
    return statements


def create_db_schema(conn, sql_path: str | Path) -> None:
    """Load a MySQL script (schema) into the database."""
    # utf-8-sig strips a BOM if the file has one.
    sql_text = Path(sql_path).read_text(encoding="utf-8-sig")
    statements = parse_mysql_script(sql_text)
    print(f"Parsed {len(statements)} statements from {sql_path}")

    executed = skipped = 0
    for i, stmt in enumerate(statements, start=1):
        if stmt.upper().lstrip().startswith(_SKIP_PREFIXES):
            skipped += 1
            continue
        try:
            conn.execute(text(stmt))
            executed += 1
        except Exception as e:
            preview = stmt[:200].replace("\n", " ")
            raise RuntimeError(
                f"Failed on statement {i}/{len(statements)}: {preview}...\n"
                f"Underlying error: {e}"
            ) from e

    print(f"Done. Executed {executed}, skipped {skipped}")


def create_schema_and_seed():
    
    # Connect to the server WITHOUT selecting a database so that
    # `CREATE SCHEMA sakila` in the schema file can actually run.
    server_engine = create_engine(SERVER_URL, future=True)
    try:
        with server_engine.begin() as conn:
            create_db_schema(conn, Path(__file__).resolve().parent / "sakila-updated-schema.sql")
    finally:
        server_engine.dispose()

    # load seeder in a second engine that targets /sakila (which now exists):
    sakila_engine = create_engine(SAKILA_URL, future=True)
    try:
        
        counts = seed_sakila(engine=sakila_engine)
        print("Seeded: ",counts)
    finally:
        sakila_engine.dispose()


if __name__ == "__main__":
    create_schema_and_seed()