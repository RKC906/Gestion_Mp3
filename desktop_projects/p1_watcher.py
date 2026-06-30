import os
import time
import json
import pika
from shared_logger import setup_logger

# --- CONFIGURATION LOCALISÉE ---
WATCH_DIR = "/home/cedric/S6/Mr_Naina/musique"  # Le dossier à surveiller (crée-le sur ton ordi)
CHECK_INTERVAL_SECONDS = 10    # Pour tes tests, 10s c'est mieux que 10mn !
QUEUE_NAME = "queue_fichiers_detectes"

# Initialisation du logger partagé
logger = setup_logger("Programme 1")

def scan_directory():
    """Scanne le dossier et retourne uniquement les chemins absolus des fichiers MP3."""
    if not os.path.exists(WATCH_DIR):
        os.makedirs(WATCH_DIR)
        logger.info(f"Dossier de surveillance créé automatiquement : {WATCH_DIR}")
        return []

    mp3_files = []
    # Lecture du répertoire
    for filename in os.listdir(WATCH_DIR):
        # Filtrage strict : uniquement l'extension .mp3 (insensible à la casse)
        if filename.lower().endswith('.mp3'):
            full_path = os.path.abspath(os.path.join(WATCH_DIR, filename))
            mp3_files.append(full_path)
            
    return mp3_files

def send_to_rabbitmq(filepath):
    """Se connecte à RabbitMQ et publie le chemin du fichier dans la Queue 1."""
    try:
        # Connexion au serveur RabbitMQ local
        connection = pika.BlockingConnection(pika.ConnectionParameters(host='localhost'))
        channel = connection.channel()

        # Déclaration de la file d'attente (si elle n'existe pas déjà)
        channel.queue_declare(queue=QUEUE_NAME, durable=True)

        # Structuration du message au format JSON
        message = {"filepath": filepath}
        
        # Envoi du message
        channel.basic_publish(
            exchange='',
            routing_key=QUEUE_NAME,
            body=json.dumps(message),
            properties=pika.BasicProperties(
                delivery_mode=2,  # Rendre le message persistant
            )
        )
        
        # Journalisation demandée : Heure - Programme - Fichier détecté
        logger.info(f"Fichier MP3 détecté \n\t{filepath}")
        
        connection.close()
    except Exception as e:
        logger.error(f"Erreur de connexion à RabbitMQ ou d'envoi : {str(e)}")

def main():
    logger.info(f"Démarrage de la surveillance dans le dossier : {os.path.abspath(WATCH_DIR)}")
    
    while True:
        try:
            # Récupération de la liste des chemins
            files = scan_directory()
            
            # Si des fichiers sont trouvés, on les envoie un par un
            for filepath in files:
                send_to_rabbitmq(filepath)
                
            # Temporisation configurable avant le prochain scan
            time.sleep(CHECK_INTERVAL_SECONDS)
            
        except KeyboardInterrupt:
            logger.info("Arrêt du Programme 1 par l'utilisateur.")
            break
        except Exception as e:
            logger.error(f"Une exception est survenue dans la boucle principale : {str(e)}")
            time.sleep(5)

if __name__ == "__main__":
    main()
