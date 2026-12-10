import hashlib
import os
import tempfile
import time
from pathlib import Path

import pandas as pd
import snowflake.connector
from dotenv import load_dotenv, find_dotenv


def _load_streamlit_snowflake_secrets() -> dict[str, str]:
    """Lit les identifiants Snowflake depuis `st.secrets` (Streamlit Community Cloud ou `.streamlit/secrets.toml`)."""
    try:
        import streamlit as st

        secrets = st.secrets
        if not secrets:
            return {}
    except Exception:
        return {}

    result: dict[str, str] = {}
    try:
        sf_section = secrets.get("snowflake")
    except Exception:
        sf_section = None

    if sf_section:
        mapping = {
            "account": "SNOWFLAKE_ACCOUNT",
            "user": "SNOWFLAKE_USER",
            "token": "SNOWFLAKE_TOKEN",
            "pat": "SNOWFLAKE_PAT",
            "password": "SNOWFLAKE_PASSWORD",
            "role": "SNOWFLAKE_ROLE",
            "warehouse": "SNOWFLAKE_WAREHOUSE",
            "database": "SNOWFLAKE_DATABASE",
            "schema": "SNOWFLAKE_SCHEMA",
        }
        for key, env_key in mapping.items():
            try:
                val = sf_section.get(key) or sf_section.get(env_key)
            except Exception:
                val = None
            if val is not None and str(val).strip():
                result[env_key] = str(val).strip()

    for env_key in (
        "SNOWFLAKE_ACCOUNT",
        "SNOWFLAKE_USER",
        "SNOWFLAKE_TOKEN",
        "SNOWFLAKE_PAT",
        "SNOWFLAKE_PASSWORD",
        "SNOWFLAKE_ROLE",
        "SNOWFLAKE_WAREHOUSE",
        "SNOWFLAKE_DATABASE",
        "SNOWFLAKE_SCHEMA",
    ):
        if env_key not in result:
            try:
                val = secrets.get(env_key)
            except Exception:
                val = None
            if val is not None and str(val).strip():
                result[env_key] = str(val).strip()

    return result


class SnowflakeClient:
    """Client centralisé Snowflake avec authentification PAT (.env ou st.secrets) et cache Parquet de 1 h."""

    def __init__(self, cache_dir: str = ".cache_snowflake", cache_ttl: int = 3600):
        current_dir = Path(__file__).resolve().parent
        project_root = current_dir.parent if current_dir.name == "4 - Analyse" else current_dir

        # 1. Charge les secrets Streamlit (Streamlit Community Cloud / .streamlit/secrets.toml)
        self._secrets = _load_streamlit_snowflake_secrets()

        # 2. Recherche et charge un éventuel fichier .env local
        env_path = find_dotenv(usecwd=True)
        if not env_path:
            for candidate in [project_root / ".env", current_dir / ".env"]:
                if candidate.exists():
                    env_path = str(candidate)
                    break

        if env_path:
            load_dotenv(dotenv_path=env_path, override=True)

        has_credentials = bool(
            self._get_setting("SNOWFLAKE_ACCOUNT")
            and self._get_setting("SNOWFLAKE_TOKEN", "SNOWFLAKE_PAT", "SNOWFLAKE_PASSWORD")
        )
        if not env_path and not has_credentials:
            raise FileNotFoundError(
                "Configuration Snowflake introuvable : renseignez `[snowflake]` dans "
                "`.streamlit/secrets.toml` (ou Streamlit Cloud Secrets) ou placez un `.env` dans : "
                f"{project_root / '.env'}"
            )

        target_cache = Path(cache_dir) if Path(cache_dir).is_absolute() else (project_root / cache_dir)
        try:
            target_cache.mkdir(parents=True, exist_ok=True)
            self.cache_dir = target_cache
        except OSError:
            self.cache_dir = Path(tempfile.gettempdir()) / "parcoursup_cache_snowflake"
            self.cache_dir.mkdir(parents=True, exist_ok=True)

        self.cache_ttl = cache_ttl
        self.conn = None

    def _get_setting(self, *keys: str, default: str | None = None) -> str | None:
        for key in keys:
            val = self._secrets.get(key)
            if val:
                return val
            val = os.getenv(key)
            if val:
                return val
        return default

    def connect(self):
        """Ouvre une connexion à Snowflake via Programmatic Access Token (PAT)."""
        if self.conn is None or self.conn.is_closed():
            account = self._get_setting("SNOWFLAKE_ACCOUNT")
            user = self._get_setting("SNOWFLAKE_USER", "user")
            token = self._get_setting("SNOWFLAKE_TOKEN", "SNOWFLAKE_PAT", "SNOWFLAKE_PASSWORD")

            if not account or not token:
                raise ValueError(
                    f"Variables Snowflake manquantes (SNOWFLAKE_ACCOUNT={account!r}, "
                    f"SNOWFLAKE_TOKEN={'défini' if token else 'vide'}). "
                    "Vérifiez `[snowflake]` dans secrets.toml ou votre fichier .env."
                )

            self.conn = snowflake.connector.connect(
                account=account,
                user=user,
                authenticator="programmatic_access_token",
                token=token,
                role=self._get_setting("SNOWFLAKE_ROLE"),
                warehouse=self._get_setting("SNOWFLAKE_WAREHOUSE", "warehouse", default="PARCOURSUP"),
                database=self._get_setting("SNOWFLAKE_DATABASE", "database", default="PCS_DATA"),
                schema=self._get_setting("SNOWFLAKE_SCHEMA", "schema", default="STAGING"),
                login_timeout=10,
                network_timeout=15,
                enable_server_session_keep_alive_auto_detection=False,
            )
        return self.conn

    def close(self):
        """Ferme proprement la connexion Snowflake."""
        if self.conn is not None and not self.conn.is_closed():
            self.conn.close()
            self.conn = None

    def __enter__(self):
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

    def _get_cache_path(self, sql: str) -> Path:
        query_hash = hashlib.sha256(sql.strip().encode("utf-8")).hexdigest()
        return self.cache_dir / f"{query_hash}.parquet"

    def query(self, sql: str, refresh: bool = False) -> pd.DataFrame:
        """Exécute une requête SQL et retourne un DataFrame pandas (mis en cache 1 h)."""
        cache_path = self._get_cache_path(sql)

        if not refresh and cache_path.exists():
            age = time.time() - cache_path.stat().st_mtime
            if age < self.cache_ttl:
                return pd.read_parquet(cache_path)

        conn = self.connect()
        cur = conn.cursor()
        try:
            cur.execute(sql)
            df = cur.fetch_pandas_all()
        except Exception:
            cur.execute(sql)
            rows = cur.fetchall()
            columns = [col[0] for col in cur.description] if cur.description else []
            df = pd.DataFrame(rows, columns=columns)
        finally:
            cur.close()

        df.to_parquet(cache_path, index=False)

        return df