from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
import shutil
import os
from pathlib import Path
import uuid

from ..deps import get_db
from ..deps_auth import get_current_user
from .. import models

router = APIRouter(prefix="/upload", tags=["Upload"])

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".webp"}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB


@router.post("/profile-photo")
async def upload_profile_photo(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    if not file.filename:
        raise HTTPException(status_code=400, detail="Nenhum arquivo fornecido")
    
    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Formato não permitido. Use: {', '.join(ALLOWED_EXTENSIONS)}"
        )
    
    contents = await file.read()
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="Arquivo muito grande (máx: 5MB)")
    
    filename = f"{uuid.uuid4()}{file_ext}"
    file_path = UPLOAD_DIR / filename
    
    if current_user.foto_perfil:
        old_photo = UPLOAD_DIR / current_user.foto_perfil
        if old_photo.exists():
            old_photo.unlink()
    
    with open(file_path, "wb") as f:
        f.write(contents)
    
    current_user.foto_perfil = filename
    db.commit()
    
    return {
        "message": "Foto enviada com sucesso",
        "filename": filename,
        "url": f"/uploads/{filename}"
    }


@router.delete("/profile-photo")
def delete_profile_photo(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    if not current_user.foto_perfil:
        raise HTTPException(status_code=404, detail="Nenhuma foto de perfil cadastrada")
    
    file_path = UPLOAD_DIR / current_user.foto_perfil
    if file_path.exists():
        file_path.unlink()
    
    current_user.foto_perfil = None
    db.commit()
    
    return {"message": "Foto removida com sucesso"}
