import os
from pathlib import Path

import yaml
from dotenv import load_dotenv

load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parents[2]

def load_paths(cfg_name: str = "paths.yaml") -> dict:
    """
    Load project-specific paths from config/paths.yaml.
    Falls back to paths.example.yaml if needed.
    """
    cfg_dir = PROJECT_ROOT / "config"
    cfg = cfg_dir / cfg_name
    if not cfg.exists():
        cfg = cfg_dir / "paths.example.yaml"
    with cfg.open("r") as f:
        paths = yaml.safe_load(f)

    # Expand ~ and env vars
    def expand(v):
        if isinstance(v, str):
            return Path(os.path.expandvars(os.path.expanduser(v)))
        if isinstance(v, dict):
            return {k: expand(x) for k, x in v.items()}
        return v

    return expand(paths)

def get_secrets() -> dict:
    """Return RavenPack / Refinitiv keys from environment."""
    return {
        "rp_api_key": os.getenv("RP_API_KEY", ""),
        "refinitiv_app_key": os.getenv("REFINITIV_APP_KEY", ""),
    }
