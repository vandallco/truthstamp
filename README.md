# TruthStamp

> Protocolo descentralizado de autenticación de contenido.  
> Si el hash está registrado en Stellar, el contenido es auténtico.

**Hackathon PunaTech 2026 · Sponsors: Stellar + Arkiv**

---

## El problema

En 2026, los deepfakes crecieron un 900% y el contenido sintético puede representar hasta el 90% de los medios online. Cualquiera puede publicar una imagen o video falso y atribuirlo a una fuente legítima — no existe una forma sencilla, abierta y sin intermediarios de verificar la autenticidad.

Los estándares actuales como C2PA usan servidores centralizados que pueden ser manipulados y cuya metadata es eliminada por plataformas como Instagram o Twitter.

---

## La solución

TruthStamp registra el hash SHA-256 de cualquier archivo (foto, video, PDF) directamente en Stellar blockchain en el momento exacto de su publicación. El hash es inmutable — si el contenido fue alterado aunque sea un pixel, el hash no coincide.

> *"Un periodista publica una investigación. El gobierno la tilda de fake.  
> Pero el hash está en Stellar. Inmutable. Innegable."*

---

## Cómo funciona

```
Periodista sube un archivo
        ↓
SHA-256 + pHash calculados 100% en el navegador
(el archivo nunca sale del dispositivo)
        ↓
Hash anclado en Stellar (ManageData) + Arkiv (entidad on-chain)
        ↓
Cualquier persona sube el mismo archivo → verificación instantánea
✅ Auténtico / ❌ No registrado
```

La verificación usa **doble capa**:
- **SHA-256** — coincidencia exacta byte a byte
- **pHash** — coincidencia perceptual para detectar recompresiones de plataformas

---

## Stack técnico

| Capa | Tecnología |
|------|-----------|
| Frontend | Vite + React + TypeScript |
| Backend | Flask (Python) |
| Blockchain 1 | Stellar Testnet — ManageData operations |
| Blockchain 2 | Arkiv Braga testnet — `@arkiv-network/sdk` |
| Hashing | Web Crypto API (SHA-256) + DCT perceptual hash |
| Deploy | Netlify (frontend) + Render (backend) |

---

## Estructura del proyecto

```
truthstamp/
├── frontend/          # Vite + React app
│   └── src/
│       ├── lib/
│       │   ├── arkiv.ts     # Arkiv SDK: registro + verificación
│       │   ├── hash.ts      # SHA-256 + pHash en browser
│       │   └── stellar.ts   # Stellar explorer links
│       └── pages/
│           ├── Home.tsx       # Upload UI estilo VirusTotal
│           ├── Register.tsx   # Flujo de registro
│           ├── Verify.tsx     # Flujo de verificación
│           └── Certificate.tsx # Certificado descargable
├── backend/           # Flask API
│   ├── app.py               # Endpoints REST
│   └── stellar_service.py   # Stellar ManageData operations
├── docs/              # Arquitectura, pitch, ideas
└── scripts/           # Setup de cuenta Stellar testnet
```

---

## Setup local

```bash
# Frontend
cd frontend
npm install
npm run dev        # http://localhost:5173

# Backend
cd backend
pip install -r requirements.txt
cp .env.example .env   # completar con keys de Stellar testnet
flask run              # http://localhost:5000
```

### Variables de entorno

| Variable | Descripción |
|----------|-------------|
| `REGISTRY_PUBLIC_KEY` | Cuenta Stellar que actúa como registro (backend) |
| `REGISTRY_SECRET_KEY` | Secret key para firmar transacciones (backend) |
| `VITE_ARKIV_PRIVATE_KEY` | Clave EVM para escribir en Arkiv Braga testnet (opcional) |

> Generar cuenta Stellar testnet: `python scripts/setup_stellar.py`

---

## Flujo de verificación

La verificación consulta ambas blockchains en cascada:

1. **Arkiv** — búsqueda exacta por SHA-256
2. **Stellar** — fallback para registros anteriores a Arkiv
3. **Arkiv** — coincidencia perceptual por pHash

Esto garantiza que todos los registros son encontrables independientemente de cuándo fueron creados.

---

## Equipo — Hookia · PunaTech 2026

## 🔒 Seguridad

TruthStamp es, en su núcleo, un proyecto de **integridad y autenticidad de contenido**:

- **Hashing criptográfico SHA-256** — cada archivo se identifica por su hash (validado a 64 hex en el
  backend, `app.py`). Cambiar un solo bit cambia el hash → manipulación detectable.
- **Hashing perceptual (pHash)** — complementa al SHA-256 para detectar manipulaciones incluso tras
  recompresión o reescalado, donde el hash criptográfico cambiaría pero el contenido es "el mismo" visualmente.
- **Anclaje en blockchain** (Stellar / Arkiv testnet) — sella un timestamp inmutable e independiente:
  prueba de existencia e integridad que nadie puede reescribir a posteriori.
- **Diseño que preserva la privacidad** — se registra y ancla **solo el hash**, nunca el archivo original;
  el contenido nunca sale del dispositivo del usuario.

Modelo de amenaza que aborda: desinformación y evidencia manipulada — poder demostrar que una pieza de
contenido existía en un momento dado y no fue alterada.

> Construido en el hackathon PunaTech 2026. Sección de seguridad ampliada por el autor (perfil SOC / Blue Team).
