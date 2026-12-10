"""Tests unitaires et tests UI (`AppTest`) pour l'authentification Streamlit."""

from __future__ import annotations

import hashlib
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import auth  # noqa: E402


class AuthLogicTests(unittest.TestCase):
    """Tests unitaires de hachage, vérification et liste blanche."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.argon_hash = auth.hash_password("Secret-Parcoursup-2026!")

    def test_argon2_hash_and_verify(self) -> None:
        self.assertTrue(self.argon_hash.startswith("$argon2"))
        self.assertTrue(auth.verify_password("Secret-Parcoursup-2026!", self.argon_hash))
        self.assertFalse(auth.verify_password("mauvais-mdp", self.argon_hash))
        self.assertFalse(auth.verify_password("", self.argon_hash))
        self.assertFalse(auth.verify_password("Secret-Parcoursup-2026!", "plaintext"))

    def test_legacy_sha256_salted_verify(self) -> None:
        salt = "mon-sel-parcoursup"
        digest = hashlib.sha256((salt + "MotDePasse123").encode("utf-8")).hexdigest()
        self.assertTrue(auth.verify_password("MotDePasse123", digest, salt=salt))
        self.assertFalse(auth.verify_password("MotDePasse123", digest, salt="autre-sel"))
        self.assertFalse(auth.verify_password("Autre", digest, salt=salt))

    def test_authenticate_user_respects_allowed_users_whitelist(self) -> None:
        cfg = auth.AuthConfig(
            users={
                "loic": auth.UserRecord("loic", self.argon_hash, "Loïc", "admin"),
                "invite": auth.UserRecord("invite", self.argon_hash, "Invité", "user"),
            },
            allowed_users=frozenset({"loic"}),
            source="test",
        )
        with patch.object(auth, "load_auth_config", return_value=cfg):
            user = auth.authenticate_user(" Loic ", "Secret-Parcoursup-2026!")
            self.assertIsNotNone(user)
            assert user is not None
            self.assertEqual(user.username, "loic")
            self.assertEqual(user.display_name, "Loïc")
            self.assertEqual(user.role, "admin")

            # Compte existant avec bon mot de passe mais absent de allowed_users -> refusé
            self.assertIsNone(
                auth.authenticate_user("invite", "Secret-Parcoursup-2026!")
            )
            # Mauvais mot de passe -> refusé
            self.assertIsNone(auth.authenticate_user("loic", "wrong"))

    def test_empty_allowed_users_denies_all(self) -> None:
        cfg = auth.AuthConfig(
            users={"loic": auth.UserRecord("loic", self.argon_hash, "Loïc")},
            allowed_users=frozenset(),
            source="test",
        )
        with patch.object(auth, "load_auth_config", return_value=cfg):
            self.assertIsNone(auth.authenticate_user("loic", "Secret-Parcoursup-2026!"))

    def test_parse_auth_section_supports_string_and_dict_users(self) -> None:
        cfg = auth._parse_auth_section(
            {
                "allowed_users": ["Loic", "Emilie"],
                "users": {
                    "loic": self.argon_hash,
                    "emilie": {
                        "password_hash": self.argon_hash,
                        "name": "Émilie",
                        "role": "analyst",
                    },
                },
            },
            source="test",
        )
        self.assertEqual(cfg.allowed_users, frozenset({"loic", "emilie"}))
        self.assertEqual(cfg.users["loic"].display_name, "loic")
        self.assertEqual(cfg.users["emilie"].display_name, "Émilie")
        self.assertEqual(cfg.users["emilie"].role, "analyst")


class StreamlitAppAuthTests(unittest.TestCase):
    """Tests d'intégration AppTest sur `app.py` et `4 - Analyse/PCS_BAC.py`."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.argon_hash = auth.hash_password("BonMotDePasse!2026")
        cls.auth_secrets = {
            "allowed_users": ["loic"],
            "users": {
                "loic": {
                    "password_hash": cls.argon_hash,
                    "name": "Loïc",
                    "role": "admin",
                },
                "non_autorise": cls.argon_hash,
            },
        }
        cls.missing_secrets_path = PROJECT_ROOT / ".streamlit" / "__missing_test_secrets__.toml"

    def _run_app_test(self, script_path: Path, with_secrets: bool = True) -> AppTest:
        at = AppTest.from_file(str(script_path), default_timeout=15)
        if with_secrets:
            at.secrets["auth"] = self.auth_secrets
        return at.run()

    def test_app_py_missing_secrets_fails_closed(self) -> None:
        with (
            patch.object(auth.st, "secrets", {}),
            patch.object(auth, "DEFAULT_SECRETS_PATH", self.missing_secrets_path),
            patch.dict(os.environ, {}, clear=False),
        ):
            os.environ.pop("SF_APP_USERS", None)
            at = self._run_app_test(PROJECT_ROOT / "app.py", with_secrets=False)

        self.assertFalse(at.exception)
        self.assertTrue(at.warning)
        self.assertFalse(at.session_state["auth_authenticated"])
        self.assertEqual(len(at.sidebar.selectbox), 0)

    def test_app_py_login_whitelist_navigation_and_logout(self) -> None:
        at = self._run_app_test(PROJECT_ROOT / "app.py")
        self.assertFalse(at.exception)
        self.assertFalse(at.session_state["auth_authenticated"])
        self.assertEqual(len(at.sidebar.selectbox), 0)

        # Accès direct aux pages protégées sans authentification -> bloqué (non enregistrées dans st.navigation)
        with self.assertRaises(ValueError):
            at.switch_page("5 - App_pages/8_Exploration.py")
        with self.assertRaises(ValueError):
            at.switch_page("5 - App_pages/9_Methodologie.py")

        # Soumission avec champs vides -> message d'erreur de validation
        at.form_submit_button[0].click().run()
        self.assertFalse(at.exception)
        self.assertFalse(at.session_state["auth_authenticated"])
        self.assertTrue(at.error)
        self.assertIn("Veuillez saisir", at.error[0].value)

        # Tentative utilisateur hors liste blanche (même avec bon mot de passe)
        at.text_input(key="auth_login_username").set_value("non_autorise")
        at.text_input(key="auth_login_password").set_value("BonMotDePasse!2026")
        at.form_submit_button[0].click().run()
        self.assertFalse(at.exception)
        self.assertFalse(at.session_state["auth_authenticated"])
        self.assertTrue(at.error)
        self.assertIn("incorrect", at.error[0].value)

        # Tentative mauvais mot de passe
        at.text_input(key="auth_login_username").set_value("loic")
        at.text_input(key="auth_login_password").set_value("mauvais")
        at.form_submit_button[0].click().run()
        self.assertFalse(at.exception)
        self.assertFalse(at.session_state["auth_authenticated"])
        self.assertTrue(at.error)
        self.assertIn("incorrect", at.error[0].value)

        # Connexion valide
        at.text_input(key="auth_login_username").set_value("loic")
        at.text_input(key="auth_login_password").set_value("BonMotDePasse!2026")
        at.form_submit_button[0].click().run()
        self.assertFalse(at.exception)
        self.assertTrue(at.session_state["auth_authenticated"])
        self.assertEqual(at.session_state["auth_username"], "loic")
        self.assertEqual(at.session_state["auth_display_name"], "Loïc")
        self.assertNotIn("auth_login_password", at.session_state)

        # Vérification des filtres et navigation vers les pages protégées (Exploration + Méthodologie)
        self.assertGreaterEqual(len(at.sidebar.selectbox), 3)
        at.switch_page("5 - App_pages/8_Exploration.py").run()
        self.assertFalse(at.exception)
        self.assertGreaterEqual(len(at.dataframe), 1)

        at.switch_page("5 - App_pages/9_Methodologie.py").run()
        self.assertFalse(at.exception)
        self.assertGreaterEqual(len(at.title), 1)

        # Déconnexion depuis la barre latérale sur une sous-page -> retour à l'écran de connexion
        at.sidebar.button(key="auth_logout_button").click().run()
        self.assertFalse(at.exception)
        self.assertFalse(at.session_state["auth_authenticated"])
        self.assertIsNone(at.session_state["auth_username"])
        self.assertEqual(len(at.sidebar.selectbox), 0)
        self.assertGreaterEqual(len(at.form_submit_button), 1)

        # Reconnexion possible après déconnexion
        at.text_input(key="auth_login_username").set_value("loic")
        at.text_input(key="auth_login_password").set_value("BonMotDePasse!2026")
        at.form_submit_button[0].click().run()
        self.assertFalse(at.exception)
        self.assertTrue(at.session_state["auth_authenticated"])

    def test_pcs_bac_streamlit_login_and_logout(self) -> None:
        at = self._run_app_test(PROJECT_ROOT / "4 - Analyse" / "PCS_BAC.py")
        self.assertFalse(at.exception)
        self.assertFalse(at.session_state["auth_authenticated"])
        self.assertEqual(len(at.metric), 0)

        # Utilisateur non autorisé refusé
        at.text_input(key="auth_login_username").set_value("non_autorise")
        at.text_input(key="auth_login_password").set_value("BonMotDePasse!2026")
        at.form_submit_button[0].click().run()
        self.assertFalse(at.exception)
        self.assertFalse(at.session_state["auth_authenticated"])
        self.assertTrue(at.error)

        # Connexion valide -> accès aux métriques du tableau de bord
        at.text_input(key="auth_login_username").set_value("loic")
        at.text_input(key="auth_login_password").set_value("BonMotDePasse!2026")
        at.form_submit_button[0].click().run()
        self.assertFalse(at.exception)
        self.assertTrue(at.session_state["auth_authenticated"])
        self.assertGreaterEqual(len(at.metric), 4)

        # Déconnexion
        at.button(key="auth_logout_button").click().run()
        self.assertFalse(at.exception)
        self.assertFalse(at.session_state["auth_authenticated"])
        self.assertEqual(len(at.metric), 0)


if __name__ == "__main__":
    unittest.main()
