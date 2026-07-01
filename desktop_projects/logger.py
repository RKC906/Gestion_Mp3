import json
import pika
import logging
from datetime import datetime
import config

LOG_FILE = "app_desktop.log"

def setup_logger(program_name):
    """Configure un logger spécifique pour chaque programme partageant le même fichier."""
    logger = logging.getLogger(program_name)
    
    if not logger.handlers:
        logger.setLevel(logging.INFO)
        
        # Ton format personnalisé : Nom du Programme - Heure : Message
        formatter = logging.Formatter('%(name)s - %(asctime)s : %(message)s', datefmt='%Hh%M')
        
        # Gestion de l'écriture dans le fichier texte local
        file_handler = logging.FileHandler(LOG_FILE, encoding='utf-8')
        file_handler.setFormatter(formatter)
        
        # Affichage simultané dans le terminal local
        stream_handler = logging.StreamHandler()
        stream_handler.setFormatter(formatter)
        
        logger.addHandler(file_handler)
        logger.addHandler(stream_handler)
        
    return logger

def log_action(programme: str, message: str, niveau: str = "INFO"):
    # 1. Utilisation de ton Logger local (Fichier + Console avec ton format)
    local_logger = setup_logger(programme)
    if niveau.upper() == "ERROR":
        local_logger.error(message)
    else:
        local_logger.info(message)

    # 2. Envoi simultané à RabbitMQ pour le Logger Centralisé (display_log.py)
    log_payload = {
        "timestamp": datetime.now().isoformat(),
        "programme": programme,
        "niveau": niveau,
        "message": message
    }

    try:
        connection = pika.BlockingConnection(pika.ConnectionParameters(host=config.RABBITMQ_HOST))
        channel = connection.channel()
        
        channel.exchange_declare(exchange=config.LOG_EXCHANGE, exchange_type='topic')
        routing_key = f"log.{niveau.lower()}.{programme.lower().replace(' ', '_')}"
        
        channel.basic_publish(
            exchange=config.LOG_EXCHANGE,
            routing_key=routing_key,
            body=json.dumps(log_payload)
        )
        connection.close()
    except Exception as e:
        # En cas de panne de RabbitMQ, on l'affiche simplement sans bloquer le script
        print(f"[ERREUR CRITIQUE MQ] Impossible d'envoyer le log à RabbitMQ: {e}")