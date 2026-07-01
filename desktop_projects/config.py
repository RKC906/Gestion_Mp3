import os

# Configuration des dossiers locaux
WATCH_DIR = os.path.abspath("/home/itu/S6/Mr_Naina/Gestion_Mp3/musique_mp3")
ERROR_DIR = os.path.abspath("/home/itu/S6/Mr_Naina/Gestion_Mp3/musique_erreurs")

# Configuration de RabbitMQ
RABBITMQ_HOST = "localhost"
QUEUE_NEW_FILES = "queue_nouveaux_fichiers"
QUEUE_METADATA = "queue_metadonnees"
QUEUE_CLEANUP = "queue_nettoyage"
LOG_EXCHANGE = "exchange_logs"

# Configuration de l'API Web
API_URL = "http://127.0.0.1:8000/api/upload"