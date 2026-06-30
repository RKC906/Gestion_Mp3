from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import json
import os
import zipfile
import random
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List, Optional

# 1. Ajoute cet import tout en haut avec les autres :
from fastapi.staticfiles import StaticFiles

# 2. Ajoute cette ligne juste après la création de "SERVER_STORAGE_DIR" :
app.mount("/tracks", StaticFiles(directory=SERVER_STORAGE_DIR), name="tracks")
# ==========================================
# 🗄️ CONFIGURATION DE LA BASE DE DONNÉES SQLITE
# ==========================================
DATABASE_URL = "sqlite:///./playlist_manager.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Modèle de la table pour stocker les métadonnées (Exigence du projet)
class MP3Track(Base):
    __tablename__ = "mp3_tracks"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    artist = Column(String, index=True)
    genre = Column(String, index=True)
    duration = Column(Integer)  # En secondes
    language = Column(String, index=True)
    server_path = Column(String) # Chemin physique du fichier sur le serveur

# Création automatique de la table et du fichier .db s'ils n'existent pas
Base.metadata.create_all(bind=engine)

# ==========================================
# 🌐 CONFIGURATION DE L'API FASTAPI
# ==========================================
app = FastAPI(title="Gestionnaire MP3 & Playlist API")

# Autoriser le Front-end (Vue.js) à communiquer avec l'API plus tard (CORS)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dossier de stockage pour les fichiers physiques MP3 sur le serveur
SERVER_STORAGE_DIR = "./storage_mp3"
if not os.path.exists(SERVER_STORAGE_DIR):
    os.makedirs(SERVER_STORAGE_DIR)

@app.post("/api/upload")
async def upload_audio(
    file: UploadFile = File(...), 
    metadata: str = Form(...)
):
    """Endpoint qui reçoit les fichiers et métadonnées du Programme 3."""
    db = SessionLocal()
    try:
        # 1. Conversion de la chaîne JSON reçue en dictionnaire Python
        meta_dict = json.loads(metadata)
        
        # 2. Sauvegarde physique du fichier MP3 dans le dossier du serveur
        file_path = os.path.join(SERVER_STORAGE_DIR, file.filename)
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
            
        # 3. Enregistrement des métadonnées dans la base SQLite
        db_track = MP3Track(
            title=meta_dict.get("title", file.filename),
            artist=meta_dict.get("artist", "Artiste Inconnu"),
            genre=meta_dict.get("genre", "Inconnu"),
            duration=meta_dict.get("duration", 0),
            language=meta_dict.get("language", "Inconnu"),
            server_path=os.path.abspath(file_path) # Chemin absolu requis pour le zip plus tard
        )
        
        db.add(db_track)
        db.commit()
        db.refresh(db_track)
        
        print(f"\n[+] Succès ! {file.filename} enregistré en Base SQLite (ID: {db_track.id})")
        
        return {"status": "Success", "track_id": db_track.id}

    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Format JSON des métadonnées invalide.")
    except Exception as e:
        db.rollback()
        print(f"[-] Erreur lors du traitement : {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()

# Petit endpoint rapide pour vérifier que nos données sont bien là
@app.get("/api/tracks")
def get_all_tracks():
    """Retourne la liste de toutes les chansons avec leurs métadonnées."""
    db = SessionLocal()
    tracks = db.query(MP3Track).all()
    db.close()
    return tracks

# --- Modèle pour recevoir les critères de recherche du Front-end ---
class PlaylistCriteria(BaseModel):
    target_duration_mins: int  # ex: 32
    genre_exclude: Optional[str] = None  # ex: "Rock"
    artist_exclude: Optional[str] = None  # ex: "AmbondronA"
    language_require: Optional[str] = None  # ex: "Malagasy"

@app.post("/api/playlist/generate")
def generate_playlist(criteria: PlaylistCriteria):
    """
    Algorithme qui filtre les MP3 et sélectionne une combinaison 
    qui s'approche au maximum de la durée cible.
    """
    db = SessionLocal()
    try:
        # 1. Récupérer toutes les pistes pour le filtrage
        query = db.query(MP3Track)
        
        # Application des filtres demandés par le sujet
        if criteria.genre_exclude:
            query = query.filter(MP3Track.genre != criteria.genre_exclude)
        if criteria.artist_exclude:
            query = query.filter(MP3Track.artist != criteria.artist_exclude)
        if criteria.language_require:
            query = query.filter(MP3Track.language == criteria.language_require)
            
        available_tracks = query.all()
        
        # 2. Algorithme d'approximation de la durée (en secondes)
        target_seconds = criteria.target_duration_mins * 60
        selected_tracks = []
        current_duration = 0
        
        # Mélanger les pistes pour proposer des playlists différentes à chaque fois
        random.shuffle(available_tracks)
        
        # Approche gloutonne (Greedy) simple pour remplir le temps imparti
        for track in available_tracks:
            if current_duration + track.duration <= target_seconds + 30: # marge de 30s tolérée
                selected_tracks.append(track)
                current_duration += track.duration
                
            # Si on est pile poil ou très proche, on s'arrête
            if abs(current_duration - target_seconds) < 15:
                break
                
        return {
            "target_duration_minutes": criteria.target_duration_mins,
            "total_duration_seconds": current_duration,
            "total_duration_formatted": f"{current_duration // 60}min {current_duration % 60}s",
            "tracks": selected_tracks
        }
    finally:
        db.close()

@app.post("/api/playlist/download-zip")
def download_playlist_zip(track_ids: List[int]):
    """
    Prend une liste d'IDs de chansons, récupère les fichiers physiques,
    crée un fichier ZIP temporaire et le renvoie pour téléchargement.
    """
    db = SessionLocal()
    zip_filename = "playlist_generated.zip"
    
    try:
        # Récupérer les morceaux correspondants aux IDs envoyés par l'utilisateur
        tracks = db.query(MP3Track).filter(MP3Track.id.in_(track_ids)).all()
        
        if not tracks:
            raise HTTPException(status_code=404, detail="Aucune chanson trouvée pour ce ZIP.")
            
        # Création du fichier ZIP sur le serveur
        with zipfile.ZipFile(zip_filename, 'w') as zip_file:
            for track in tracks:
                if os.path.exists(track.server_path):
                    # Ajoute le fichier au zip en gardant juste son nom de fichier d'origine
                    zip_file.write(track.server_path, arcname=os.path.basename(track.server_path))
        
        # Renvoie le fichier ZIP au client et le supprime du serveur après envoi (via background task ou manuellement)
        return FileResponse(zip_filename, media_type="application/x-zip-compressed", filename=zip_filename)
        
    finally:
        db.close()