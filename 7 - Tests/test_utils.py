"""Tests des utilitaires de données (`utils.py`) et du cache Parquet (`SnowflakeClient`)."""

from __future__ import annotations

from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, patch

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ANALYSE_DIR = PROJECT_ROOT / "4 - Analyse"
for path_entry in (str(PROJECT_ROOT), str(ANALYSE_DIR)):
    if path_entry not in sys.path:
        sys.path.insert(0, path_entry)

import utils  # noqa: E402
from snowflake_client import SnowflakeClient  # noqa: E402


class UtilsDataTests(unittest.TestCase):
    """Vérifie le chargement des CSV Silver locaux et les filtres globaux."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.df_bac, cls.df_pcs, cls.mode = utils.charger_donnees()

    def test_charger_donnees_local_silver(self) -> None:
        self.assertTrue(
            "Snowflake SQL" in self.mode or "CSV locaux" in self.mode,
            f"Mode inattendu : {self.mode}",
        )
        self.assertGreater(len(self.df_bac), 0)
        self.assertGreater(len(self.df_pcs), 0)
        self.assertIn("academie", self.df_bac.columns)
        for col in ("academie", "admis_total", "propositions_totales", "secteur"):
            self.assertIn(col, self.df_pcs.columns)

    def test_charger_donnees_fallback_csv_si_snowflake_indisponible(self) -> None:
        utils.charger_donnees.clear()
        with patch("snowflake_client.SnowflakeClient", side_effect=FileNotFoundError("no .env")):
            df_bac, df_pcs, mode = utils.charger_donnees()
        utils.charger_donnees.clear()
        self.assertIn("CSV locaux", mode)
        self.assertGreater(len(df_bac), 0)
        self.assertGreater(len(df_pcs), 0)

    def test_appliquer_filtres_annee_et_academie(self) -> None:
        bac_2025_lille = utils.appliquer_filtres(self.df_bac, 2025, "Lille")
        self.assertGreater(len(bac_2025_lille), 0)
        self.assertEqual(set(bac_2025_lille["session"].unique()), {2025})
        self.assertEqual(set(bac_2025_lille["academie"].unique()), {"Lille"})

        pcs_all = utils.appliquer_filtres(
            self.df_pcs, "Toutes les années", "Toutes les académies"
        )
        self.assertTrue(set(pcs_all["session"].unique()).issubset({2024, 2025}))
        self.assertTrue(set(pcs_all["academie"].unique()).issubset({"Lille", "Amiens"}))


class SnowflakeClientCacheTests(unittest.TestCase):
    """Vérifie le fonctionnement du cache Parquet dans SnowflakeClient."""

    def test_parquet_cache_roundtrip(self) -> None:
        expected_df = pd.DataFrame({"session": [2024, 2025], "effectif": [100, 120]})

        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_path = Path(tmp_dir)
            env_file = tmp_path / ".env"
            env_file.write_text(
                "SNOWFLAKE_ACCOUNT=acc\nSNOWFLAKE_USER=usr\nSNOWFLAKE_TOKEN=tok\n",
                encoding="utf-8",
            )
            cache_dir = tmp_path / "cache"

            mock_cursor = MagicMock()
            mock_cursor.fetch_pandas_all.return_value = expected_df
            mock_conn = MagicMock()
            mock_conn.is_closed.return_value = False
            mock_conn.cursor.return_value = mock_cursor

            with (
                patch("snowflake_client.find_dotenv", return_value=str(env_file)),
                patch("snowflake_client.snowflake.connector.connect", return_value=mock_conn) as mock_connect,
            ):
                client = SnowflakeClient(cache_dir=str(cache_dir), cache_ttl=3600)
                df_first = client.query("SELECT 1")
                df_second = client.query("SELECT 1")

                self.assertEqual(mock_connect.call_count, 1)
                self.assertEqual(mock_cursor.execute.call_count, 1)
                pd.testing.assert_frame_equal(df_first, expected_df)
                pd.testing.assert_frame_equal(df_second, expected_df)

                parquet_files = list(cache_dir.glob("*.parquet"))
                self.assertEqual(len(parquet_files), 1)
                self.assertEqual(list(cache_dir.glob("*.pkl")), [])

    def test_snowflake_client_reads_streamlit_secrets_without_dotenv(self) -> None:
        expected_df = pd.DataFrame({"session": [2025], "effectif": [42]})
        fake_secrets = {
            "SNOWFLAKE_ACCOUNT": "org-cloud",
            "SNOWFLAKE_USER": "cloud_user",
            "SNOWFLAKE_TOKEN": "cloud_pat_token",
            "SNOWFLAKE_WAREHOUSE": "PARCOURSUP",
            "SNOWFLAKE_DATABASE": "PCS_DATA",
            "SNOWFLAKE_SCHEMA": "STAGING",
        }
        with tempfile.TemporaryDirectory() as tmp_dir:
            cache_dir = Path(tmp_dir) / "cache"
            mock_cursor = MagicMock()
            mock_cursor.fetch_pandas_all.return_value = expected_df
            mock_conn = MagicMock()
            mock_conn.is_closed.return_value = False
            mock_conn.cursor.return_value = mock_cursor

            with (
                patch("snowflake_client.find_dotenv", return_value=""),
                patch("snowflake_client._load_streamlit_snowflake_secrets", return_value=fake_secrets),
                patch("snowflake_client.snowflake.connector.connect", return_value=mock_conn) as mock_connect,
            ):
                client = SnowflakeClient(cache_dir=str(cache_dir), cache_ttl=3600)
                df = client.query("SELECT 2")

                self.assertEqual(mock_connect.call_count, 1)
                _, kwargs = mock_connect.call_args
                self.assertEqual(kwargs["account"], "org-cloud")
                self.assertEqual(kwargs["user"], "cloud_user")
                self.assertEqual(kwargs["token"], "cloud_pat_token")
                self.assertEqual(kwargs["warehouse"], "PARCOURSUP")
                pd.testing.assert_frame_equal(df, expected_df)


if __name__ == "__main__":
    unittest.main()
