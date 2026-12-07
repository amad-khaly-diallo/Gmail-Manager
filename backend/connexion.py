"""Autorise l'app sur Gmail et enregistre token.json. À relancer chaque semaine en mode test."""

import os

from google_auth_oauthlib.flow import InstalledAppFlow

from app.config import CREDENTIALS_PATH, SCOPES, TOKEN_PATH


def main() -> None:
    flow = InstalledAppFlow.from_client_secrets_file(str(CREDENTIALS_PATH), SCOPES)
    creds = flow.run_local_server(port=0)
    fd = os.open(TOKEN_PATH, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        f.write(creds.to_json())
    print(f"Token enregistré dans {TOKEN_PATH}")


if __name__ == "__main__":
    main()
