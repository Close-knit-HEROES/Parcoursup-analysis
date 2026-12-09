"""Authentification locale pour les applications Streamlit du projet.

Lit la liste blanche (`allowed_users`) et les comptes configurés (`[auth.users]`)
depuis `.streamlit/secrets.toml` (via `st.secrets` ou lecture directe à la racine
du dépôt). Les mots de passe sont vérifiés avec Argon2id (`argon2-cffi`), avec
prise en charge optionnelle des empreintes SHA-256 salées héritées.
"""

from __future__ import annotations

import argparse
from collections.abc import Mapping
from dataclasses import dataclass
import getpass
import hashlib
import hmac
import os
from pathlib import Path
import sys
import tomllib
from typing import Any

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError
import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError

PROJECT_ROOT = Path(__file__).resolve().parent
DEFAULT_SECRETS_PATH = PROJECT_ROOT / ".streamlit" / "secrets.toml"

AUTH_STATE_KEY = "auth_authenticated"
AUTH_USER_KEY = "auth_username"
AUTH_NAME_KEY = "auth_display_name"
AUTH_ROLE_KEY = "auth_role"

_PASSWORD_HASHER = PasswordHasher()
# Hash factice valide utilisé pour égaliser le temps de réponse en cas d'utilisateur inconnu.
_DUMMY_ARGON2_HASH = (
    "$argon2id$v=19$m=65536,t=3,p=4$p+EG3gCyVkcXNwEpORnebg"
    "$y2kxWhH4B6Nm1jTORnSDVLYghWqGQv5hrkpoUv98t2E"
)


@dataclass(frozen=True, slots=True)
class UserRecord:
    """Représente un compte utilisateur configuré."""

    username: str
    password_hash: str
    display_name: str
    role: str = "user"


@dataclass(frozen=True, slots=True)
class AuthConfig:
    """Configuration d'authentification chargée depuis secrets ou variables d'environnement."""

    users: dict[str, UserRecord]
    allowed_users: frozenset[str] | None
    salt: str = ""
    source: str = ""
    error: str | None = None


def _to_plain_dict(value: Any) -> Any:
    """Convertit récursivement un Mapping (ex. AttrDict Streamlit) en dict standard."""
    if isinstance(value, Mapping):
        return {str(k): _to_plain_dict(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_to_plain_dict(item) for item in value]
    return value


def _is_sha256_hex(value: str) -> bool:
    """Indique si la chaîne correspond à un condensat SHA-256 hexadécimal de 64 caractères."""
    return len(value) == 64 and all(ch in "0123456789abcdefABCDEF" for ch in value)


def normalize_username(username: str) -> str:
    """Normalise un identifiant utilisateur pour la comparaison."""
    return username.strip().lower()


def hash_password(password: str) -> str:
    """Génère un hash Argon2id sécurisé pour un mot de passe en clair."""
    if not password:
        raise ValueError("Le mot de passe ne peut pas être vide.")
    return _PASSWORD_HASHER.hash(password)


def verify_password(password: str, stored_hash: str, salt: str = "") -> bool:
    """Vérifie un mot de passe contre un hash Argon2id ou SHA-256 salé."""
    if not password or not stored_hash:
        return False

    if stored_hash.startswith("$argon2"):
        try:
            return bool(_PASSWORD_HASHER.verify(stored_hash, password))
        except (VerifyMismatchError, VerificationError, InvalidHashError):
            return False

    if _is_sha256_hex(stored_hash):
        candidate = hashlib.sha256((salt + password).encode("utf-8")).hexdigest()
        return hmac.compare_digest(stored_hash.lower(), candidate.lower())

    return False


def _parse_users_mapping(raw_users: Any) -> dict[str, UserRecord]:
    """Construit la table des utilisateurs depuis `[auth.users]`."""
    users: dict[str, UserRecord] = {}
    if not isinstance(raw_users, Mapping):
        return users

    for raw_username, entry in raw_users.items():
        raw_name_str = str(raw_username).strip()
        norm_username = normalize_username(raw_name_str)
        if not norm_username:
            continue

        if isinstance(entry, str):
            pwd_hash = entry.strip()
            display_name = raw_name_str
            role = "user"
        elif isinstance(entry, Mapping):
            pwd_hash = str(entry.get("password_hash", "")).strip()
            display_name = str(entry.get("name", raw_name_str)).strip() or raw_name_str
            role = str(entry.get("role", "user")).strip() or "user"
        else:
            continue

        if pwd_hash:
            users[norm_username] = UserRecord(
                username=norm_username,
                password_hash=pwd_hash,
                display_name=display_name,
                role=role,
            )

    return users


def _parse_allowed_users(raw_auth: Mapping[str, Any]) -> frozenset[str] | None:
    """Extrait la liste blanche `allowed_users` si présente dans `[auth]`."""
    if "allowed_users" not in raw_auth:
        return None

    raw_allowed = raw_auth["allowed_users"]
    if isinstance(raw_allowed, (list, tuple, set, frozenset)):
        return frozenset(
            normalize_username(str(item)) for item in raw_allowed if str(item).strip()
        )
    if isinstance(raw_allowed, str):
        return frozenset(
            normalize_username(item) for item in raw_allowed.split(",") if item.strip()
        )
    return frozenset()


def _parse_auth_section(raw_auth: Mapping[str, Any], source: str) -> AuthConfig:
    """Parse le dictionnaire `[auth]` en `AuthConfig`."""
    users = _parse_users_mapping(raw_auth.get("users", {}))
    allowed_users = _parse_allowed_users(raw_auth)
    salt = str(raw_auth.get("salt", os.getenv("SF_APP_SALT", "")))
    return AuthConfig(
        users=users,
        allowed_users=allowed_users,
        salt=salt,
        source=source,
    )


def _load_env_fallback() -> AuthConfig | None:
    """Compatibilité avec la configuration héritée `SF_APP_USERS` / `SF_APP_SALT`."""
    raw_users = os.getenv("SF_APP_USERS", "").strip()
    if not raw_users:
        return None

    users: dict[str, UserRecord] = {}
    for entry in raw_users.split(","):
        if ":" not in entry:
            continue
        raw_user, pwd_hash = entry.strip().split(":", 1)
        norm_user = normalize_username(raw_user)
        if norm_user and pwd_hash.strip():
            users[norm_user] = UserRecord(
                username=norm_user,
                password_hash=pwd_hash.strip(),
                display_name=raw_user.strip(),
            )

    raw_allowed = os.getenv("SF_APP_ALLOWED_USERS", "").strip()
    allowed_users = (
        frozenset(
            normalize_username(item) for item in raw_allowed.split(",") if item.strip()
        )
        if raw_allowed
        else None
    )

    if not users:
        return None

    return AuthConfig(
        users=users,
        allowed_users=allowed_users,
        salt=os.getenv("SF_APP_SALT", ""),
        source="env:SF_APP_USERS",
    )


def load_auth_config() -> AuthConfig | None:
    """Charge la configuration `[auth]` depuis `st.secrets`, `secrets.toml` ou `.env`."""
    try:
        if "auth" in st.secrets:
            raw_auth = _to_plain_dict(st.secrets["auth"])
            if isinstance(raw_auth, Mapping):
                return _parse_auth_section(raw_auth, source="st.secrets")
    except (StreamlitSecretNotFoundError, FileNotFoundError, KeyError):
        pass

    if DEFAULT_SECRETS_PATH.exists():
        try:
            parsed = tomllib.loads(DEFAULT_SECRETS_PATH.read_text(encoding="utf-8"))
        except (OSError, tomllib.TOMLDecodeError) as exc:
            return AuthConfig(
                users={},
                allowed_users=frozenset(),
                source=str(DEFAULT_SECRETS_PATH),
                error=f"Impossible de lire `{DEFAULT_SECRETS_PATH}` : {exc}",
            )
        raw_auth = parsed.get("auth")
        if isinstance(raw_auth, Mapping):
            return _parse_auth_section(raw_auth, source=str(DEFAULT_SECRETS_PATH))

    return _load_env_fallback()


def authenticate_user(username: str, password: str) -> UserRecord | None:
    """Vérifie les identifiants et l'appartenance à la liste blanche `allowed_users`."""
    config = load_auth_config()
    if config is None or config.error or not config.users:
        verify_password(password or "invalid", _DUMMY_ARGON2_HASH)
        return None

    norm_username = normalize_username(username)
    is_allowed = (
        config.allowed_users is None or norm_username in config.allowed_users
    )
    record = config.users.get(norm_username)

    if not norm_username or not is_allowed or record is None:
        verify_password(password or "invalid", _DUMMY_ARGON2_HASH)
        return None

    if not verify_password(password, record.password_hash, salt=config.salt):
        return None

    return record


def init_auth_state() -> None:
    """Initialise les clés de session d'authentification si elles n'existent pas."""
    if AUTH_STATE_KEY not in st.session_state:
        st.session_state[AUTH_STATE_KEY] = False
    if AUTH_USER_KEY not in st.session_state:
        st.session_state[AUTH_USER_KEY] = None
    if AUTH_NAME_KEY not in st.session_state:
        st.session_state[AUTH_NAME_KEY] = None
    if AUTH_ROLE_KEY not in st.session_state:
        st.session_state[AUTH_ROLE_KEY] = None


def is_authenticated() -> bool:
    """Indique si la session courante est authentifiée."""
    init_auth_state()
    return bool(st.session_state.get(AUTH_STATE_KEY, False))


def logout() -> None:
    """Réinitialise l'état d'authentification de la session courante."""
    st.session_state[AUTH_STATE_KEY] = False
    st.session_state[AUTH_USER_KEY] = None
    st.session_state[AUTH_NAME_KEY] = None
    st.session_state[AUTH_ROLE_KEY] = None


def render_login_page(
    *,
    app_title: str = "Baccalauréat & Parcoursup",
    subtitle: str = "Accès réservé aux utilisateurs autorisés.",
) -> None:
    """Affiche le formulaire de connexion centré et met à jour la session en cas de succès."""
    init_auth_state()
    config = load_auth_config()

    _, center, _ = st.columns([1, 1.4, 1])
    with center:
        with st.container(border=True):
            st.title(app_title, icon=":material/lock:")
            st.caption(subtitle)

            if config is not None and config.error:
                st.error(
                    config.error,
                    title="Erreur de configuration d'authentification",
                    icon=":material/error:",
                )
                return

            if config is None or not config.users:
                st.warning(
                    "Aucun compte configuré dans `.streamlit/secrets.toml`. "
                    "Copiez `.streamlit/secrets.toml.example` vers `.streamlit/secrets.toml`, "
                    "générez un mot de passe hashé avec `python auth.py --hash`, "
                    "puis renseignez `allowed_users` et `[auth.users]`.",
                    title="Configuration d'authentification requise",
                    icon=":material/warning:",
                )
                return

            if config.allowed_users is not None and len(config.allowed_users) == 0:
                st.warning(
                    "La liste `allowed_users` dans `.streamlit/secrets.toml` est vide : "
                    "aucun utilisateur n'est actuellement autorisé à se connecter.",
                    title="Accès restreint",
                    icon=":material/shield:",
                )

            with st.form("auth_login_form", clear_on_submit=False, border=False):
                username = st.text_input(
                    "Identifiant",
                    key="auth_login_username",
                    placeholder="prenom.nom ou email",
                    autocomplete="username",
                    icon=":material/person:",
                )
                password = st.text_input(
                    "Mot de passe",
                    key="auth_login_password",
                    type="password",
                    placeholder="Votre mot de passe",
                    autocomplete="current-password",
                    icon=":material/key:",
                )
                submitted = st.form_submit_button(
                    "Se connecter",
                    type="primary",
                    icon=":material/login:",
                    width="stretch",
                )

            if submitted:
                if not username or not username.strip() or not password:
                    st.error(
                        "Veuillez saisir un identifiant et un mot de passe.",
                        icon=":material/error:",
                    )
                    return

                user = authenticate_user(username, password)
                if user is None:
                    st.error(
                        "Identifiant ou mot de passe incorrect, ou compte non autorisé.",
                        icon=":material/error:",
                    )
                    return

                st.session_state[AUTH_STATE_KEY] = True
                st.session_state[AUTH_USER_KEY] = user.username
                st.session_state[AUTH_NAME_KEY] = user.display_name
                st.session_state[AUTH_ROLE_KEY] = user.role
                st.rerun()


def require_authentication(
    *,
    app_title: str = "Baccalauréat & Parcoursup",
    subtitle: str = "Accès réservé aux utilisateurs autorisés.",
) -> bool:
    """Retourne True si l'utilisateur est connecté, sinon affiche la page de connexion."""
    if is_authenticated():
        return True
    render_login_page(app_title=app_title, subtitle=subtitle)
    return False


def render_sidebar_user() -> None:
    """Affiche l'utilisateur connecté et le bouton de déconnexion dans la barre latérale."""
    if not is_authenticated():
        return

    display_name = (
        st.session_state.get(AUTH_NAME_KEY)
        or st.session_state.get(AUTH_USER_KEY)
        or "Utilisateur"
    )
    with st.sidebar:
        with st.container(border=True):
            st.caption(f":material/account_circle: Connecté : **{display_name}**")
            st.button(
                "Se déconnecter",
                key="auth_logout_button",
                icon=":material/logout:",
                width="stretch",
                on_click=logout,
            )


def _cli_main(argv: list[str] | None = None) -> int:
    """Utilitaire CLI pour générer un hash Argon2id prêt pour `.streamlit/secrets.toml`."""
    parser = argparse.ArgumentParser(
        description="Génère un hash Argon2id pour `.streamlit/secrets.toml`."
    )
    parser.add_argument(
        "--hash",
        action="store_true",
        help="Demande un mot de passe de manière masquée et affiche son hash Argon2id.",
    )
    parser.add_argument(
        "--username",
        default="",
        help="Identifiant optionnel pour afficher le bloc prêt à copier dans secrets.toml.",
    )
    args = parser.parse_args(argv)

    if not args.hash:
        parser.print_help()
        return 0

    pwd1 = getpass.getpass("Mot de passe : ")
    pwd2 = getpass.getpass("Confirmer le mot de passe : ")
    if pwd1 != pwd2:
        print("Erreur : les mots de passe ne correspondent pas.", file=sys.stderr)
        return 1
    if not pwd1:
        print("Erreur : le mot de passe ne peut pas être vide.", file=sys.stderr)
        return 1

    hashed = hash_password(pwd1)
    print("\nHash Argon2id généré :")
    print(hashed)

    if args.username.strip():
        norm_user = normalize_username(args.username)
        print("\nExtrait pour .streamlit/secrets.toml :")
        print("[auth]")
        print(f'allowed_users = ["{norm_user}"]')
        print("\n[auth.users]")
        print(f'{norm_user} = "{hashed}"')

    return 0


if __name__ == "__main__":
    raise SystemExit(_cli_main())
