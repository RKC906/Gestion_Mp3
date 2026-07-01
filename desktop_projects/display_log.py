import pika
import json
import config

def callback(ch, method, properties, body):
    try:
        # Décodage du message JSON envoyé par les différents programmes
        log_data = json.loads(body.decode('utf-8'))
        timestamp = log_data.get("timestamp", "")
        programme = log_data.get("programme", "Inconnu")
        niveau = log_data.get("niveau", "INFO")
        message = log_data.get("message", "")
        
        # Formatage propre pour ton terminal centralisé
        formatted_log = f"[{niveau.upper()}] {programme} : {message}"
        print(formatted_log)
        
        # Écriture sécurisée dans le fichier de sauvegarde centralisé
        with open("app_logs.log", "a", encoding="utf-8") as out:
            out.write(f"{timestamp} - {formatted_log}\n")
            
    except Exception as e:
        print(f"[ERREUR AFFICHAGE] Impossible de traiter le log reçu : {e}")

def main():
    try:
        connection = pika.BlockingConnection(pika.ConnectionParameters(host=config.RABBITMQ_HOST))
        channel = connection.channel()
        
        # Déclaration de l'échange au format 'topic' pour intercepter tous les niveaux de logs
        channel.exchange_declare(exchange=config.LOG_EXCHANGE, exchange_type='topic')
        
        # Création d'une queue temporaire exclusive à cette instance d'affichage
        result = channel.queue_declare(queue='', exclusive=True)
        queue_name = result.method.queue
        
        # Liaison de la queue : on écoute absolument tous les flux de logs (log.#)
        channel.queue_bind(exchange=config.LOG_EXCHANGE, queue=queue_name, routing_key="log.#")
        
        print("======================================================")
        print(" 📊 TABLEAU DE BORD DES LOGS CENTRALISÉS EN ATTENTE... ")
        print("======================================================")
        
        channel.basic_consume(queue=queue_name, on_message_callback=callback, auto_ack=True)
        channel.start_consuming()
        
    except KeyboardInterrupt:
        print("\n👋 Fermeture du tableau de bord des logs.")
    except Exception as e:
        print(f"[ERREUR RÈSEAU MQ] Échec de connexion au serveur de logs : {e}")

if __name__ == "__main__":
    main()