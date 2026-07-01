import os
import json
import zipfile
import random
import hashlib
from typing import List, Optional
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, ForeignKey, Table
from sqlalchemy.orm import sessionmaker, declarative_base, relationship

# ==========================================
# 💾 CONFIGURATION ET MODÈLES DE LA BASE DE DONNÉES
# ==========================================
DATABASE_URL = "sqlite:///./playlist_manager.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Table d'association Many-to-Many entre Playlists et Traces MP3
playlist_track_association = Table(
    "playlist_track",
    Base.metadata,
    Column("playlist_id", Integer, ForeignKey("playlists.id", ondelete="CASCADE"), primary_key=True),
    Column("track_id", Integer, ForeignKey("mp3_tracks.id", ondelete="CASCADE"), primary_key=True)
)

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    password = Column(String, nullable=False)  # Stocké haché en SHA-256

class MP3Track(Base):
    __tablename__ = "mp3_tracks"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    artist = Column(String, index=True)
    genre = Column(String, index=True)
    duration = Column(Integer)
    language = Column(String, index=True)
    server_path = Column(String)

class Playlist(Base):
    __tablename__ = "playlists"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    
    # Relation bidirectionnelle vers les morceaux
    tracks = relationship("MP3Track", secondary=playlist_track_association, lazy="joined")

# Initialisation des tables SQLite
Base.metadata.create_all(bind=engine)

# ==========================================
# 🚀 INITIALISATION DE L'API FASTAPI
# ==========================================
app = FastAPI(title="Gestionnaire MP3 Pro - ITU")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

SERVER_STORAGE_DIR = "./storage_mp3"
if not os.path.exists(SERVER_STORAGE_DIR):
    os.makedirs(SERVER_STORAGE_DIR)

app.mount("/tracks", StaticFiles(directory=SERVER_STORAGE_DIR), name="tracks")

# ==========================================
# 📋 SCHÉMAS DE VALIDATION (PYDANTIC)
# ==========================================
class UserAuthSchema(BaseModel):
    username: str
    password: str

class PlaylistCriteria(BaseModel):
    target_duration_mins: int  
    genre_exclude: Optional[str] = None  
    artist_exclude: Optional[str] = None  
    language_require: Optional[str] = None  
    genres_blacklist: List[str] = []   
    artists_blacklist: List[str] = []  

class SavePlaylistSchema(BaseModel):
    user_id: int
    name: str
    track_ids: List[int]

class MergePlaylistSchema(BaseModel):
    user_id: int
    new_name: str
    track_ids: List[int]  # Contient la sélection brute des morceaux provenant des playlists choisies

# Dependancy pour obtenir la session DB
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ==========================================
# 🔐 SYSTEME D'AUTHENTIFICATION (LOGIN/REGISTER)
# ==========================================
def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

@app.post("/api/auth/register")
def register(data: UserAuthSchema, db=Depends(get_db)):
    existing_user = db.query(User).filter(User.username == data.username).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Ce nom d'utilisateur est déjà pris.")
    
    new_user = User(username=data.username, password=hash_password(data.password))
    db.add(new_user)
    db.commit()
    return {"status": "Success", "message": "Compte créé avec succès"}

@app.post("/api/auth/login")
def login(data: UserAuthSchema, db=Depends(get_db)):
    user = db.query(User).filter(User.username == data.username).first()
    if not user or user.password != hash_password(data.password):
        raise HTTPException(status_code=401, detail="Identifiants incorrects.")
    return {"id": user.id, "username": user.username}

# ==========================================
# 🎵 GESTION DES TRACKS ET DE L'UPLOAD
# ==========================================
@app.post("/api/mp3")
@app.post("/api/upload")
async def upload_audio(
    file: UploadFile = File(...), 
    metadata: Optional[str] = Form(None),
    title: Optional[str] = Form(None),
    artist: Optional[str] = Form(None),
    genre: Optional[str] = Form(None),
    duration: Optional[int] = Form(None),
    language: Optional[str] = Form(None),
    db=Depends(get_db)
):
    try:
        file_path = os.path.join(SERVER_STORAGE_DIR, file.filename)
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
            
        if metadata:
            meta_dict = json.loads(metadata)
            track_title = meta_dict.get("title", file.filename)
            track_artist = meta_dict.get("artist", "Artiste Inconnu")
            track_genre = meta_dict.get("genre", "Inconnu")
            track_duration = meta_dict.get("duration", 0)
            track_lang = meta_dict.get("language", "Inconnu")
        else:
            track_title = title if title else file.filename
            track_artist = artist if artist else "Artiste Inconnu"
            track_genre = genre if genre else "Inconnu"
            track_duration = duration if duration else 0
            track_lang = language if language else "Inconnu"

        db_track = MP3Track(
            title=track_title,
            artist=track_artist,
            genre=track_genre,
            duration=int(track_duration),
            language=track_lang,
            server_path=os.path.abspath(file_path)
        )
        db.add(db_track)
        db.commit()
        db.refresh(db_track)
        return {"status": "Success", "track_id": db_track.id}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/tracks")
def get_all_tracks(db=Depends(get_db)):
    return db.query(MP3Track).all()

# --- NOUVELLE ROUTE : Recherche pour le remplacement manuel ---
@app.get("/api/songs")
def search_songs(search: str = "", db=Depends(get_db)):
    """
    Recherche des morceaux par titre ou par artiste (insensible à la casse)
    pour alimenter la modale de remplacement manuel du frontend.
    """
    if not search:
        return []
    return db.query(MP3Track).filter(
        (MP3Track.title.ilike(f"%{search}%")) | 
        (MP3Track.artist.ilike(f"%{search}%"))
    ).all()

# ==========================================
# 🛠️ ALGORITHME ET GESTION DES PLAYLISTS PERSISTANTES
# ==========================================
@app.post("/api/playlist/generate")
def generate_playlist(criteria: PlaylistCriteria, db=Depends(get_db)):
    query = db.query(MP3Track)
    if criteria.genres_blacklist:
        query = query.filter(~MP3Track.genre.in_(criteria.genres_blacklist))
    if criteria.artists_blacklist:
        query = query.filter(~MP3Track.artist.in_(criteria.artists_blacklist))
    if criteria.genre_exclude:
        query = query.filter(MP3Track.genre != criteria.genre_exclude)
    if criteria.artist_exclude:
        query = query.filter(MP3Track.artist != criteria.artist_exclude)
    if criteria.language_require:
        query = query.filter(MP3Track.language == criteria.language_require)
        
    available_tracks = query.all()
    target_seconds = criteria.target_duration_mins * 60
    selected_tracks = []
    current_duration = 0
    
    random.shuffle(available_tracks)
    for track in available_tracks:
        if current_duration + track.duration <= target_seconds + 30:
            selected_tracks.append(track)
            current_duration += track.duration
        if abs(current_duration - target_seconds) < 15:
            break
            
    return {
        "target_duration_minutes": criteria.target_duration_mins,
        "total_duration_seconds": current_duration,
        "total_duration_formatted": f"{current_duration // 60}min {current_duration % 60}s",
        "tracks": selected_tracks
    }

@app.post("/api/playlists/save")
def save_user_playlist(payload: SavePlaylistSchema, db=Depends(get_db)):
    """Enregistre de manière persistante une playlist générée pour un utilisateur."""
    tracks = db.query(MP3Track).filter(MP3Track.id.in_(payload.track_ids)).all()
    if not tracks:
        raise HTTPException(status_code=400, detail="Aucun morceau valide sélectionné pour cette playlist.")
        
    new_playlist = Playlist(name=payload.name, user_id=payload.user_id)
    new_playlist.tracks = tracks
    
    db.add(new_playlist)
    db.commit()
    return {"status": "Success", "playlist_id": new_playlist.id}

@app.get("/api/playlists")
def get_user_playlists(user_id: int, db=Depends(get_db)):
    """Récupère toutes les playlists sauvegardées d'un utilisateur donné."""
    return db.query(Playlist).filter(Playlist.user_id == user_id).all()

# ==========================================
# 🔀 ACCORDION : ROUTE DE FUSION DES PLAYLISTS SANS DOUBLONS
# ==========================================
@app.post("/api/playlists/merge")
def merge_playlists(payload: MergePlaylistSchema, db=Depends(get_db)):
    """
    Prend une suite brute d'IDs de chansons sélectionnées depuis plusieurs playlists,
    applique un filtrage par set() pour garantir l'absence totale de doublons,
    puis crée une nouvelle playlist unique fusionnée.
    """
    if not payload.track_ids:
        raise HTTPException(status_code=400, detail="Veuillez sélectionner au moins une chanson à fusionner.")
        
    # --- SECURITÉ DOUBLONS : Conversion en Python SET pour éliminer les doublons d'IDs ---
    clean_unique_ids = list(set(payload.track_ids))
    
    # Récupération des entités correspondantes en Base
    tracks = db.query(MP3Track).filter(MP3Track.id.in_(clean_unique_ids)).all()
    
    # Création de la playlist fusionnée
    merged_playlist = Playlist(name=payload.new_name, user_id=payload.user_id)
    merged_playlist.tracks = tracks
    
    db.add(merged_playlist)
    db.commit()
    
    return {
        "status": "Success", 
        "playlist_id": merged_playlist.id,
        "total_inserted": len(tracks),
        "ignored_duplicates_count": len(payload.track_ids) - len(clean_unique_ids)
    }

@app.post("/api/playlist/download-zip")
def download_playlist_zip(track_ids: List[int], db=Depends(get_db)):
    zip_filename = "playlist_generated.zip"
    tracks = db.query(MP3Track).filter(MP3Track.id.in_(track_ids)).all()
    if not tracks:
        raise HTTPException(status_code=404, detail="Aucune chanson trouvée.")
    with zipfile.ZipFile(zip_filename, 'w') as zip_file:
        for track in tracks:
            if os.path.exists(track.server_path):
                zip_file.write(track.server_path, arcname=os.path.basename(track.server_path))
    return FileResponse(zip_filename, media_type="application/x-zip-compressed", filename=zip_filename)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)