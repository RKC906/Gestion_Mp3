import os
import shutil
import json
import pika
import config
from logger import log_action

def callback(ch, method, properties, body):
    try:
        # Décodage du message de nettoyage envoyé par le Programme 3
        data = json.loads(body.decode('utf-8'))
        file_path = data.get("file_path")
        success = data.get("success", False)

        if not file_path:
            ch.basic_ack(delivery_tag=method.delivery_tag)
            return

        file_name = os.path.basename(file_path)

        # Vérification de l'existence physique du fichier
        if not os.path.exists(file_path):
            log_action("Programme 4", f"Fichier déjà introuvable sur le disque : {file_name}", "WARNING")
            ch.basic_ack(delivery_tag=method.delivery_tag)
            return

        if success:
            # SCÉNARIO A : Le fichier a été accepté par l'API -> Suppression définitive
            os.remove(file_path)
            log_action("Programme 4", f"🧹 Nettoyage : {file_name} supprimé avec succès du dossier de surveillance.")
        else:
            # SCÉNARIO B : Fichier blacklisté, trop long ou rejeté -> Déplacement en quarantaine
            if not os.path.exists(config.ERROR_DIR):
                os.makedirs(config.ERROR_DIR)
            
            destination = os.path.join(config.ERROR_DIR, file_name)
            shutil.move(file_path, destination)
            log_action("Programme 4", f"🛡️ Sécurité : {file_name} préservé et déplacé dans la quarantaine (musique_erreurs).", "WARNING")

        # Acquitement du message RabbitMQ après traitement réussi
        ch.basic_ack(delivery_tag=method.delivery_tag)

    except Exception as e:
        log_action("Programme 4", f"Erreur critique lors du traitement : {e}", "ERROR")
        # On acquitte pour éviter de bloquer la file en cas de message corrompu
        ch.basic_ack(delivery_tag=method.delivery_tag)

def main():
    try:
        connection = pika.BlockingConnection(pika.ConnectionParameters(host=config.RABBITMQ_HOST))
        channel = connection.channel()
        channel.queue_declare(queue=config.QUEUE_CLEANUP, durable=False)

        log_action("Programme 4", "Aiguilleur-Nettoyeur prêt et à l'écoute de la Queue 3...")
        channel.basic_consume(queue=config.QUEUE_CLEANUP, on_message_callback=callback, auto_ack=False)
        channel.start_consuming()
        
    except KeyboardInterrupt:
        print("\n👋 Fermeture du Programme 4.")
    except Exception as e:
        print(f"[ERREUR RÈSEAU] Impossible de connecter le nettoyeur à RabbitMQ : {e}")

if __name__ == "__main__":
    main()