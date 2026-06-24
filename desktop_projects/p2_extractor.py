import pika
import json
import os
from datetime import datetime
from tinytag import TinyTag
from shared_logger import setup_logger

# --- CONFIGURATION ---
INPUT_QUEUE = "queue_fichiers_detectes"
OUTPUT_QUEUE = "queue_metadonnees_extraites"

# Initialisation du logger partagé pour le Programme 2
logger = setup_logger("Programme 2")

def extract_metadata(filepath):
    """Extrait les métadonnées du fichier MP3 à l'aide de TinyTag."""
    try:
        tag = TinyTag.get(filepath)
        
        # Récupération des données ou affectation d'une valeur par défaut si vide
        metadata = {
            "title": tag.title if tag.title else os.path.basename(filepath),
            "artist": tag.artist if tag.artist else "Artiste Inconnu",
            "genre": tag.genre if tag.genre else "Inconnu",
            "duration": round(tag.duration) if tag.duration else 0, # Durée en secondes
            "language": "Malagasy" # Par défaut ou à adapter si dispo dans vos tags customs
        }
        return metadata
    except Exception as e:
        logger.error(f"Impossible de lire les métadonnées de {filepath} : {str(e)}")
        return None

def callback(ch, method, properties, body):
    """Fonction déclenchée à chaque réception d'un message dans la Queue 1."""
    try:
        # Lecture du message provenant du Programme 1
        data = json.loads(body.decode('utf-8'))
        filepath = data.get("filepath")
        
        if not filepath or not os.path.exists(filepath):
            ch.basic_ack(delivery_tag=method.delivery_tag)
            return

        filename = os.path.basename(filepath)
        heure_debut = datetime.now().strftime("%Hh%Mmin%Ss")
        
        # Log de début d'extraction comme demandé par Mr Naina
        logger.info(f"Extraction démarrée pour {filename}")

        # Extraction des tags MP3
        metadata = extract_metadata(filepath)
        
        if metadata:
            # Préparation du message enrichi pour le Programme 3
            output_message = {
                "filepath": filepath,
                "metadata": metadata
            }
            
            # Publication dans la Queue 2
            ch.basic_publish(
                exchange='',
                routing_key=OUTPUT_QUEUE,
                body=json.dumps(output_message),
                properties=pika.BasicProperties(
                    delivery_mode=2, # Rendre le message persistant
                )
            )
            
            heure_fin = datetime.now().strftime("%Hh%Mmin%Ss")
            # Log de fin d'extraction
            logger.info(f"Extraction terminée à {heure_fin} pour {filename}")
        
        # Accuser réception du message à RabbitMQ (il est supprimé de la Queue 1)
        ch.basic_ack(delivery_tag=method.delivery_tag)

    except Exception as e:
        logger.error(f"Erreur lors du traitement du message : {str(e)}")
        # En cas d'erreur de traitement, on ne supprime pas le message de la Queue 1
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)

def main():
    try:
        connection = pika.BlockingConnection(pika.ConnectionParameters(host='localhost'))
        channel = connection.channel()

        # Déclaration des deux files d'attente
        channel.queue_declare(queue=INPUT_QUEUE, durable=True)
        channel.queue_declare(queue=OUTPUT_QUEUE, durable=True)

        # Configuration pour traiter un seul message à la fois (Fair Dispatch)
        channel.basic_qos(prefetch_count=1)
        
        # Consommer la Queue 1
        channel.basic_consume(queue=INPUT_QUEUE, on_message_callback=callback)

        logger.info("En attente de fichiers MP3 pour extraction. Pour quitter, faites CTRL+C")
        channel.start_consuming()

    except KeyboardInterrupt:
        logger.info("Arrêt du Programme 2 par l'utilisateur.")
    except Exception as e:
        logger.error(f"Erreur de connexion RabbitMQ dans le Programme 2 : {str(e)}")

if __name__ == "__main__":
    main()