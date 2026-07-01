import os
import json
import pika
import requests
import config
from logger import log_action

BLACKLIST_FILE = "blacklist.json"
DURATION_LIMIT_FILE = "duration_limit.json"

def check_blacklist(artist: str, genre: str):
    """Vérifie si l'artiste ou le genre est présent dans le fichier JSON de blacklist."""
    if not os.path.exists(BLACKLIST_FILE):
        return False, ""
    try:
        with open(BLACKLIST_FILE, "r", encoding="utf-8") as f:
            blacklist_data = json.load(f)
        
        blacklisted_genres = [g.lower().strip() for g in blacklist_data.get("genres", [])]
        blacklisted_artists = [a.lower().strip() for a in blacklist_data.get("artists", [])]
        
        if genre and genre.lower().strip() in blacklisted_genres:
            return True, f"Le genre '{genre}' fait partie de la blacklist locale."
        if artist and artist.lower().strip() in blacklisted_artists:
            return True, f"L'artiste '{artist}' fait partie de la blacklist locale."
    except Exception as e:
        log_action("Programme 3", f"Erreur lors de la lecture de blacklist.json : {e}", "ERROR")
    return False, ""

def check_duration_limit(duration_seconds: int):
    """
    Vérifie si la durée du fichier dépasse la limite configurée en secondes.
    """
    if not os.path.exists(DURATION_LIMIT_FILE):
        return False, ""
    try:
        with open(DURATION_LIMIT_FILE, "r", encoding="utf-8") as f:
            limit_data = json.load(f)
        
        max_duration = limit_data.get("max_duration_seconds", 0)
        
        if max_duration > 0 and duration_seconds > max_duration:
            mins_limit = max_duration // 60
            secs_limit = max_duration % 60
            mins_track = duration_seconds // 60
            secs_track = duration_seconds % 60
            return True, f"Durée de {mins_track}m {secs_track}s supérieure à la limite de {mins_limit}m {secs_limit}s ({max_duration}s)."
    except Exception as e:
        log_action("Programme 3", f"Erreur lors de la lecture de duration_limit.json : {e}", "ERROR")
    return False, ""

def callback(ch, method, properties, body):
    metadata = json.loads(body.decode('utf-8'))
    file_path = metadata["file_path"]
    file_name = os.path.basename(file_path)

    log_action("Programme 3", f"Analyse, filtrage et envoi de {file_name} → en cours...")

    if not os.path.exists(file_path):
        log_action("Programme 3", f"Fichier introuvable localement : {file_path}", "ERROR")
        ch.basic_ack(delivery_tag=method.delivery_tag)
        return

    track_title = metadata.get("title", file_name)
    track_artist = metadata.get("artist", "Inconnu")
    track_genre = metadata.get("genre", "Inconnu")
    track_duration = int(metadata.get("duration", 0))

    # --- ÉTAPES DE FILTRAGE SÉCURISÉ ---
    is_blacklisted, blacklist_reason = check_blacklist(track_artist, track_genre)
    is_too_long, duration_reason = check_duration_limit(track_duration)
    
    status_api = False

    if is_blacklisted:
        log_action("Programme 3", f"🚫 REJET BLACKLIST pour {file_name} ➔ {blacklist_reason}", "WARNING")
    elif is_too_long:
        log_action("Programme 3", f"⏳ REJET DURÉE pour {file_name} ➔ {duration_reason}", "WARNING")
    else:
        try:
            form_fields = {
                "title": str(track_title),
                "artist": str(track_artist),
                "genre": str(track_genre),
                "duration": str(track_duration),
                "language": str(metadata.get("language", "Inconnu")) if metadata.get("language") else "Inconnu"
            }

            with open(file_path, "rb") as f:
                files = {"file": (file_name, f, "audio/mpeg")}
                response = requests.post(config.API_URL, data=form_fields, files=files)

            if response.status_code in [200, 201]:
                log_action("Programme 3", f"API a accepté le fichier {file_name}")
                status_api = True
            else:
                log_action("Programme 3", f"Refus API ({response.status_code}) pour {file_name}", "ERROR")
        except Exception as e:
            log_action("Programme 3", f"Erreur réseau lors de l'envoi : {e}", "ERROR")

    # Transmission du verdict final au nettoyeur (Programme 4)
    try:
        cleanup_payload = {
            "file_path": file_path,
            "success": status_api
        }
        ch.queue_declare(queue=config.QUEUE_CLEANUP, durable=False)
        ch.basic_publish(
            exchange='',
            routing_key=config.QUEUE_CLEANUP,
            body=json.dumps(cleanup_payload)
        )
        ch.basic_ack(delivery_tag=method.delivery_tag)
    except Exception as e:
        log_action("Programme 3", f"Erreur MQ Queue 3 : {e}", "ERROR")

def main():
    connection = pika.BlockingConnection(pika.ConnectionParameters(host=config.RABBITMQ_HOST))
    channel = connection.channel()
    channel.queue_declare(queue=config.QUEUE_METADATA, durable=False)

    log_action("Programme 3", "En attente de messages dans la Queue 2...")
    channel.basic_consume(queue=config.QUEUE_METADATA, on_message_callback=callback, auto_ack=False)
    channel.start_consuming()

if __name__ == "__main__":
    main()