"""
SecureVault - API MVP (Séance 2)
FastAPI + Azure SQL + Blob Storage

ATTENTION : ce code est un MVP VOLONTAIREMENT incomplet côté sécurité.
Les faiblesses sont marquées par des commentaires "# FAIBLESSE Sx".
Elles seront corrigées en séance 3 (voir le backlog sécurité).
Aucun vrai secret ne doit être commité : utilisez .env (voir .env.example).
"""

import os
import uuid
from datetime import datetime

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# --- Configuration ---------------------------------------------------------
# Les valeurs viennent de variables d'environnement (.env en local).
# FAIBLESSE S4 (MVP) : pour l'instant ces secrets sont lus depuis l'environnement
# en clair. En séance 3, ils seront déplacés vers Azure Key Vault + Managed Identity.
SQL_CONNECTION = os.getenv("SQL_CONNECTION", "")
BLOB_CONNECTION = os.getenv("BLOB_CONNECTION", "")
BLOB_CONTAINER = os.getenv("BLOB_CONTAINER", "documents")

app = FastAPI(title="SecureVault API", version="0.1-mvp")

# FAIBLESSE S2 (MVP) : CORS ouvert à tous les domaines.
# À restreindre au domaine du frontend en séance 3.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Stockage en mémoire pour le MVP (remplacé par Azure SQL ensuite)
documents_db = []
audit_log = []


class Document(BaseModel):
    id: str
    filename: str
    owner: str
    uploaded_at: str


def log_action(action: str, user: str, detail: str = ""):
    """Journalisation basique. FAIBLESSE S5 (MVP) : logs en mémoire seulement,
    non persistés et non envoyés vers Azure Monitor. À corriger en séance 3."""
    audit_log.append({
        "timestamp": datetime.utcnow().isoformat(),
        "action": action,
        "user": user,
        "detail": detail,
    })


# FAIBLESSE S1 (MVP) : aucune authentification. N'importe qui peut appeler l'API.
# En séance 3 : validation des tokens Microsoft Entra ID + dépendance FastAPI.
def get_current_user() -> str:
    # Placeholder : on fait comme si tout le monde était "demo_user".
    return "demo_user"


@app.get("/")
def root():
    return {"service": "SecureVault", "status": "MVP en ligne", "version": "0.1"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/documents", response_model=list[Document])
def list_documents():
    user = get_current_user()
    log_action("list", user)
    # FAIBLESSE S3 (MVP) : pas de filtrage par rôle.
    # Tout utilisateur voit TOUS les documents (pas de RBAC). À corriger en séance 3.
    return documents_db


@app.post("/documents", response_model=Document)
async def upload_document(file: UploadFile = File(...)):
    user = get_current_user()
    # FAIBLESSE S6 (MVP) : pas de validation du type/taille de fichier côté serveur.
    doc = Document(
        id=str(uuid.uuid4()),
        filename=file.filename,
        owner=user,
        uploaded_at=datetime.utcnow().isoformat(),
    )
    documents_db.append(doc.dict())
    log_action("upload", user, file.filename)
    # En séance 3 : envoi réel vers Blob Storage privé + lien SAS court.
    return doc


@app.get("/documents/{doc_id}")
def get_document(doc_id: str):
    user = get_current_user()
    for d in documents_db:
        if d["id"] == doc_id:
            log_action("download", user, doc_id)
            # FAIBLESSE S3 : aucun contrôle que l'utilisateur a le droit d'accéder à CE document.
            return d
    raise HTTPException(status_code=404, detail="Document introuvable")


@app.delete("/documents/{doc_id}")
def delete_document(doc_id: str):
    user = get_current_user()
    # FAIBLESSE S7 (MVP) : suppression accessible à tous, pas réservée aux admins (pas de RBAC).
    before = len(documents_db)
    documents_db[:] = [d for d in documents_db if d["id"] != doc_id]
    if len(documents_db) == before:
        raise HTTPException(status_code=404, detail="Document introuvable")
    log_action("delete", user, doc_id)
    return {"deleted": doc_id}


@app.get("/audit")
def get_audit():
    # FAIBLESSE S8 (MVP) : journal d'audit exposé publiquement, sans authentification admin.
    return audit_log
