import os
import json
import pika
import config
from logger import log_action

# Essayer d'importer mutagen pour lire les tags MP3
try:
    from mutagen.mp3 import MP3
    from mutagen.easyid3 import EasyID3
except ImportError:
    MP3 = None
    EasyID3 = None

def extract_metadata(file_path):
    """Extraie le titre, l'artiste, le genre et la durée en secondes du MP3."""
    base_name = os.path.basename(file_path)
    title = base_name
    artist = "Inconnu"
    genre = "Inconnu"
    duration = 0
    language = "Inconnu"

    if MP3 is None:
        log_action("Programme 2", "Mutagen n'est pas installé. Utilisation des valeurs par défaut.", "WARNING")
        return title, artist, genre, duration, language

    try:
        # Lecture de la durée globale du fichier audio
        audio = MP3(file_path)
        duration = int(audio.info.length)

        # Lecture des métadonnées textuelles (ID3)
        try:
            tags = EasyID3(file_path)
            title = tags.get("title", [base_name])[0]
            artist = tags.get("artist", ["Inconnu"])[0]
            genre = tags.get("genre", ["Inconnu"])[0]
            language = tags.get("language", ["Inconnu"])[0]
        except Exception:
            # Si le fichier n'a pas de tags ID3, on garde les valeurs par défaut
            pass

    except Exception as e:
        log_action("Programme 2", f"Erreur lors de l'analyse du fichier {base_name} : {e}", "ERROR")

    return title, artist, genre, duration, language

def callback(ch, method, properties, body):
    try:
        data = json.loads(body.decode('utf-8'))
        file_path = data.get("file_path")

        if not file_path or not os.path.exists(file_path):
            ch.basic_ack(delivery_tag=method.delivery_tag)
            return

        file_name = os.path.basename(file_path)
        log_action("Programme 2", f"Analyse et extraction ID3 pour {file_name}...")

        # Extraction des caractéristiques du morceau
        title, artist, genre, duration, language = extract_metadata(file_path)

        # Construction du payload complet attendu par p3_sender
        metadata_payload = {
            "file_path": file_path,
            "title": title,
            "artist": artist,
            "genre": genre,
            "duration": duration,
            "language": language
        }

        # Transfert sécurisé vers la Queue 2 (queue_metadonnees)
        ch.queue_declare(queue=config.QUEUE_METADATA, durable=False)
        ch.basic_publish(
            exchange='',
            routing_key=config.QUEUE_METADATA,
            body=json.dumps(metadata_payload)
        )

        ch.basic_ack(delivery_tag=method.delivery_tag)
        log_action("Programme 2", f"✅ Métadonnées transférées avec succès pour {file_name}")

    except Exception as e:
        log_action("Programme 2", f"Erreur lors du traitement du message : {e}", "ERROR")
        ch.basic_ack(delivery_tag=method.delivery_tag)

def main():
    try:
        connection = pika.BlockingConnection(pika.ConnectionParameters(host=config.RABBITMQ_HOST))
        channel = connection.channel()
        channel.queue_declare(queue=config.QUEUE_NEW_FILES, durable=False)

        log_action("Programme 2", "Extracteur prêt et à l'écoute de la Queue 1...")
        channel.basic_consume(queue=config.QUEUE_NEW_FILES, on_message_callback=callback, auto_ack=False)
        channel.start_consuming()

    except KeyboardInterrupt:
        print("\n👋 Fermeture du Programme 2.")
    except Exception as e:
        print(f"[ERREUR RÈSEAU] Échec de liaison avec RabbitMQ : {e}")

if __name__ == "__main__":
    main()