import pika
import json
import os
import requests
import shutil
from shared_logger import setup_logger

# --- CONFIGURATION ---
INPUT_QUEUE = "queue_metadonnees_extraites"
API_URL = "http://localhost:8000/api/upload"  # URL temporaire de votre future API Web
ERROR_DIR = "./musique_erreur"               # Dossier de quarantaine en cas d'erreur

# Initialisation du logger partagé pour le Programme 3
logger = setup_logger("Programme 3")

# Création du dossier d'erreur s'il n'existe pas
if not os.path.exists(ERROR_DIR):
    os.makedirs(ERROR_DIR)

def callback(ch, method, properties, body):
    filepath = None
    filename = "Inconnu"
    
    try:
        # 1. Extraction des données du message RabbitMQ
        data = json.loads(body.decode('utf-8'))
        filepath = data.get("filepath")
        metadata = data.get("metadata")

        if not filepath or not os.path.exists(filepath):
            logger.warning(f"Fichier introuvable localement : {filepath}")
            ch.basic_ack(delivery_tag=method.delivery_tag)
            return

        filename = os.path.basename(filepath)
        logger.info(f"Envoi vers l'API démarré pour {filename}")

        # 2. Préparation du payload (Fichier + Métadonnées)
        # On ouvre le fichier en mode binaire 'rb'
        files = {'file': open(filepath, 'rb')}
        # On passe le dictionnaire de métadonnées sous forme de chaîne JSON
        payload = {'metadata': json.dumps(metadata)}

        try:
            # 3. Envoi de la requête HTTP POST à l'API Web
            # Timeout de 10 secondes pour éviter que le script ne reste bloqué si le web est lent
            response = requests.post(API_URL, files=files, data=payload, timeout=10)
            
            # Fermeture propre du fichier après envoi
            files['file'].close()

            # 4. Vérification de la réponse de l'API
            if response.status_code in [200, 201]:
                logger.info(f"Envoi réussi (Success) pour {filename}")
                
                # Nettoyage : Suppression du fichier local original
                os.remove(filepath)
                logger.info(f"Fichier local supprimé : {filename}")
                
                # Validation du message dans RabbitMQ
                ch.basic_ack(delivery_tag=method.delivery_tag)
                
            else:
                raise requests.exceptions.RequestException(f"Le serveur a répondu avec le code {response.status_code}")

        except (requests.exceptions.RequestException, Exception) as api_error:
            # S'assurer que le fichier est fermé si l'erreur a eu lieu pendant l'envoi
            if 'file' in files and not files['file'].closed:
                files['file'].close()
                
            logger.error(f"Échec de l'envoi à l'API pour {filename} : {str(api_error)}")
            
            # 5. Gestion des erreurs (Règle Mr Naina) : Déplacement en quarantaine
            dest_path = os.path.join(ERROR_DIR, filename)
            shutil.move(filepath, dest_path)
            logger.warning(f"Fichier déplacé dans le dossier d'erreur : {dest_path}")
            
            # On acquitte le message pour libérer RabbitMQ, le problème physique étant traité
            ch.basic_ack(delivery_tag=method.delivery_tag)

    except Exception as e:
        logger.error(f"Erreur critique lors du traitement du message dans le Programme 3 : {str(e)}")
        # En cas de crash du script avant d'avoir traité le fichier, on remet le message dans la file
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)

def main():
    try:
        connection = pika.BlockingConnection(pika.ConnectionParameters(host='localhost'))
        channel = connection.channel()

        # Déclaration de la file d'attente à écouter
        channel.queue_declare(queue=INPUT_QUEUE, durable=True)

        # Un seul message à la fois
        channel.basic_qos(prefetch_count=1)
        channel.basic_consume(queue=INPUT_QUEUE, on_message_callback=callback)

        logger.info("En attente de métadonnées pour envoi vers l'API. Pour quitter : CTRL+C")
        channel.start_consuming()

    except KeyboardInterrupt:
        logger.info("Arrêt du Programme 3 par l'utilisateur.")
    except Exception as e:
        logger.error(f"Erreur de connexion RabbitMQ dans le Programme 3 : {str(e)}")

if __name__ == "__main__":
    main()