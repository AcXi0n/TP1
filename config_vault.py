import os

import hvac


def get_vault_client():
    url = os.environ.get("VAULT_ADDR", "http://localhost:8200")
    token = os.environ.get("VAULT_TOKEN", "hvs.VU8wf1UHfwLs9V0s6hmPood8")

    client = hvac.Client(url=url, token=token)

    """
    role_id = os.environ.get("VAULT_ROLE_ID")
    secret_id = os.environ.get("VAULT_SECRET_ID")
    if role_id and secret_id:
        client.auth.approle.login(role_id=role_id, secret_id=secret_id)
        
    if not client.is_authenticated:
        raise RuntimeError("Authentification HashiCorp Vault échouée")
    """
    return client

def get_kv_secret(path):
    client = get_vault_client()
    response = client.secrets.kv.read_secret_version(path=path)
    data = response["data"]["data"]
    return data