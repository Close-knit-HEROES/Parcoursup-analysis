import hashlib
import os
import time
from pathlib import Path

import pandas as pd
import snowflake.connector
from dotenv import load_dotenv, find_dotenv


class SnowflakeClient:
    """Client centralisé Snowflake avec authentification par token et cache local de 1 h."""

    def __init__(self, cache_dir: str = ".cache_snowflake", cache_ttl: int = 3600):
        current_dir = Path(__file__).resolve().parent
        project_root = current_dir.parent if current_dir.name == "4 - Analyse" else current_dir

        # Recherche et charge le fichier .env avec override=True
        env_path = find_dotenv(usecwd=True)
        if not env_path:
            for candidate in [project_root / ".env", current_dir / ".env"]:
                if candidate.exists():
                    env_path = str(candidate)
                    break

        if env_path:
            load_dotenv(dotenv_path=env_path, override=True)
        else:
            raise FileNotFoundError(
                f"Fichier .env introuvable. Placez-le dans : {project_root / '.env'}"
            )

        self.cache_dir = project_root / cache_dir
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.cache_ttl = cache_ttl
        self.conn = None

    def connect(self):
        """Ouvre une connexion à Snowflake via Programmatic Access Token (PAT)."""
        if self.conn is None or self.conn.is_closed():
            account = os.getenv("SNOWFLAKE_ACCOUNT")
            user = os.getenv("SNOWFLAKE_USER") or os.getenv("user")
            token = (
                os.getenv("SNOWFLAKE_TOKEN")
                or os.getenv("SNOWFLAKE_PAT")
                or os.getenv("SNOWFLAKE_PASSWORD")
            )

            if not account or not token:
                raise ValueError(
                    f"Variables manquantes dans le .env (SNOWFLAKE_ACCOUNT={account!r}, "
                    f"SNOWFLAKE_TOKEN={'défini' if token else 'vide'}). "
                    "Vérifiez les noms des clés dans votre fichier .env."
                )

            self.conn = snowflake.connector.connect(
                account=account,
                user=user,
                authenticator="programmatic_access_token",
                token=token,
                role=os.getenv("SNOWFLAKE_ROLE"),
                warehouse=os.getenv("SNOWFLAKE_WAREHOUSE") or os.getenv("warehouse"),
                database=os.getenv("SNOWFLAKE_DATABASE") or os.getenv("database") or "PCS_DATA",
                schema=os.getenv("SNOWFLAKE_SCHEMA") or os.getenv("schema") or "STAGING",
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