from stellar_sdk import Server, Keypair, TransactionBuilder, Network
import os
import base64
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv()

HORIZON_URL = "https://horizon-testnet.stellar.org"
server = Server(HORIZON_URL)
SECRET = os.getenv("REGISTRY_SECRET_KEY")
PUBLIC = os.getenv("REGISTRY_PUBLIC_KEY")
NETWORK = Network.TESTNET_NETWORK_PASSPHRASE

if not SECRET or not PUBLIC:
    raise RuntimeError(
        "Faltan REGISTRY_PUBLIC_KEY / REGISTRY_SECRET_KEY en .env — "
        "ejecuta: python ../scripts/setup_stellar.py"
    )

kp = Keypair.from_secret(SECRET)


def _hash_to_key(file_hash: str) -> str:
    hash_bytes = bytes.fromhex(file_hash)
    b64 = base64.urlsafe_b64encode(hash_bytes).decode().rstrip("=")
    return f"ts:{b64}"[:64]


def register_content(file_hash: str, filename: str = "unknown") -> dict:
    key = _hash_to_key(file_hash)
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    value = f"{timestamp}|{filename}"[:64]

    account = server.load_account(PUBLIC)

    tx = (
        TransactionBuilder(
            source_account=account,
            network_passphrase=NETWORK,
            base_fee=100,
        )
        .append_manage_data_op(data_name=key, data_value=value)
        .set_timeout(30)
        .build()
    )

    tx.sign(kp)
    response = server.submit_transaction(tx)

    return {
        "success": True,
        "tx_id": response["hash"],
        "key": key,
        "timestamp": timestamp,
        "ledger": response.get("ledger"),
    }


def verify_content(file_hash: str) -> dict:
    key = _hash_to_key(file_hash)

    account_data = server.accounts().account_id(PUBLIC).call()
    data_entries = account_data.get("data", {})

    if key in data_entries:
        raw = data_entries[key]
        decoded = base64.b64decode(raw).decode()

        parts = decoded.split("|", 1)
        timestamp = parts[0] if len(parts) > 0 else "unknown"
        filename = parts[1] if len(parts) > 1 else "unknown"

        return {
            "authentic": True,
            "timestamp": timestamp,
            "filename": filename,
            "tx_key": key,
            "registry_account": PUBLIC,
        }

    return {"authentic": False}


def get_account_registrations() -> list:
    account_data = server.accounts().account_id(PUBLIC).call()
    data_entries = account_data.get("data", {})

    registrations = []
    for key, raw_value in data_entries.items():
        if not key.startswith("ts:"):
            continue
        decoded = base64.b64decode(raw_value).decode()
        parts = decoded.split("|", 1)

        # Decodificar sha256 desde la clave base64url
        b64 = key[3:]  # quitar "ts:"
        b64_padded = b64 + "=" * (-len(b64) % 4)
        try:
            sha256 = base64.urlsafe_b64decode(b64_padded).hex()
        except Exception:
            sha256 = ""

        registrations.append({
            "sha256": sha256,
            "filename": parts[1] if len(parts) > 1 else "unknown",
            "timestamp": parts[0] if len(parts) > 0 else "unknown",
        })

    registrations.sort(key=lambda r: r["timestamp"], reverse=True)
    return registrations
