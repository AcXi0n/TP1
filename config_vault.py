import os

import hvac


def get_vault_client():
    url = os.environ.get("VAULT_ADDR")
    token = os.environ.get("VAULT_TOKEN")

    if not url:
        raise RuntimeError("VAULT_ADDR doit être configuré")
    if not token:
        raise RuntimeError("VAULT_TOKEN doit être configuré")

    client = hvac.Client(url=url, token=token)
    if not client.is_authenticated():
        raise RuntimeError("Authentification HashiCorp Vault échouée")
    return client


def get_kv_secret(path, key=None):
    client = get_vault_client()

    # Accepte aussi une ancienne valeur de chemin commençant par secret/data.
    kv_path = path.removeprefix("secret/data/").removeprefix("secret/")
    response = client.secrets.kv.read_secret_version(path=kv_path)
    data = response["data"]["data"]

    if key is not None:
        if key not in data:
            raise RuntimeError(f"Clé Vault '{key}' absente dans le secret '{kv_path}'")
        return data[key]
    return data