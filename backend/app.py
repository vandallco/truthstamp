"""
TruthStamp Backend — Stellar
------------------------------
Registro y verificación de contenido vía Stellar ManageData.

Registro:      POST /api/register  { sha256, phash, filename }
Verificación:  GET  /api/verify/<sha256>
Recientes:     GET  /api/registrations
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import os

app = Flask(__name__)
CORS(app)

# ─── Importar Stellar service ───

try:
    from stellar_service import (
        register_content as stellar_register,
        verify_content   as stellar_verify,
        get_account_registrations,
    )
    STELLAR_AVAILABLE = True
except Exception as e:
    STELLAR_AVAILABLE = False
    _STELLAR_ERROR = str(e)


# ─── Endpoints ───

@app.route("/api/health")
def health():
    return jsonify({
        "status": "ok",
        "stellar_available": STELLAR_AVAILABLE,
        "stellar_network": "testnet",
    })


@app.route("/api/register", methods=["POST"])
def register():
    data = request.get_json(force=True)
    sha256   = (data.get("sha256") or data.get("hash", "")).strip().lower()
    phash    = (data.get("phash") or "").strip().lower()
    filename = data.get("filename", "unknown")[:64]

    if not sha256 or len(sha256) != 64:
        return jsonify({"error": "SHA-256 invalido — debe ser 64 chars hex"}), 400

    if not STELLAR_AVAILABLE:
        return jsonify({"error": "Stellar no disponible", "detail": _STELLAR_ERROR}), 503

    try:
        result = stellar_register(sha256, filename)
        result["success"] = True
        result["sha256"]  = sha256
        result["phash"]   = phash
        result["filename"] = filename
        # Alias txHash para compatibilidad con el frontend
        if "tx_id" in result and "txHash" not in result:
            result["txHash"] = result["tx_id"]
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": "no se pudo registrar", "detail": str(e)}), 503


@app.route("/api/verify/<file_hash>")
def verify(file_hash):
    file_hash = file_hash.strip().lower()

    if len(file_hash) != 64:
        return jsonify({"error": "hash invalido"}), 400

    if not STELLAR_AVAILABLE:
        return jsonify({"authentic": False, "error": "Stellar no disponible"}), 503

    try:
        result = stellar_verify(file_hash)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": "no se pudo verificar", "detail": str(e)}), 503


@app.route("/api/registrations")
def registrations():
    if not STELLAR_AVAILABLE:
        return jsonify([])

    try:
        result = get_account_registrations()
        return jsonify(result)   # lista de {sha256, filename, timestamp}
    except Exception as e:
        return jsonify([])       # devuelve array vacío en caso de error


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=True, host="0.0.0.0", port=port)
