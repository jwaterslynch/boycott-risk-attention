"""Connect to Brandwatch DuckDB database."""

import duckdb
from pathlib import Path

from boycott_risk.config import load_paths


def connect_brandwatch(read_only: bool = True) -> duckdb.DuckDBPyConnection:
    """
    Open a connection to the Brandwatch DuckDB database.
    
    Args:
        read_only: If True, opens in read-only mode. If False, allows writes.
    
    Returns:
        DuckDBPyConnection: Connection to the Brandwatch database.
    
    Raises:
        FileNotFoundError: If the database file doesn't exist.
    """
    paths = load_paths()
    db_path = paths["brandwatch"]["duckdb_path"]
    
    if not Path(db_path).exists():
        raise FileNotFoundError(
            f"Brandwatch database not found at: {db_path}\n"
            f"Please update config/paths.yaml with the correct path."
        )
    
    con = duckdb.connect(str(db_path), read_only=read_only)
    return con

