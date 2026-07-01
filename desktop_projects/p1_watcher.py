import os
import time
import json
import pika
import config
import zipfile
from logger import log_action
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

class MP3Handler(FileSystemEventHandler):
    def __init__(self, channel):
        self.channel = channel

    def on_created(self, event):
        if event.is_directory:
            return

        file_path = os.path.abspath(event.src_path)
        file_name = os.path.basename(file_path).lower()

        # CAS 1 : C'est un fichier MP3 classique
        if file_name.endswith('.mp3'):
            log_action("Programme 1", f"🔍 Nouveau fichier MP3 détecté : {os.path.basename(file_path)}")
            time.sleep(0.5)  # Sécurité pour s'assurer que le transfert est fini
            self.send_to_queue(file_path)

        # CAS 2 : C'est un fichier ZIP contenant potentiellement des MP3
        elif file_name.endswith('.zip'):
            log_action("Programme 1", f"📦 Archive ZIP détectée : {os.path.basename(file_path)}")
            time.sleep(1.0)  # Sécurité de transfert pour les gros fichiers ZIP
            self.handle_zip_file(file_path)

    def send_to_queue(self, file_path):
        """Envoie le chemin d'un fichier MP3 vers la Queue 1."""
        payload = {"file_path": file_path}
        try:
            self.channel.queue_declare(queue=config.QUEUE_NEW_FILES, durable=False)
            self.channel.basic_publish(
                exchange='',
                routing_key=config.QUEUE_NEW_FILES,
                body=json.dumps(payload)
            )
            log_action("Programme 1", f"🚀 {os.path.basename(file_path)} envoyé avec succès à la Queue 1.")
        except Exception as e:
            log_action("Programme 1", f"Erreur lors de l'envoi vers RabbitMQ : {e}", "ERROR")

    def handle_zip_file(self, zip_path):
        """Désarchive le fichier ZIP et traite les MP3 s'y trouvant."""
        try:
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                # Liste des fichiers valides (.mp3) à l'intérieur du ZIP
                mp3_files = [f for f in zip_ref.namelist() if f.lower().endswith('.mp3') and not f.startswith('__MACOSX')]
                
                if not mp3_files:
                    log_action("Programme 1", f"⚠️ Le fichier ZIP {os.path.basename(zip_path)} ne contient aucun MP3.", "WARNING")
                    # Déplacement optionnel vers le dossier d'erreur ou suppression
                    if not os.path.exists(config.ERROR_DIR):
                        os.makedirs(config.ERROR_DIR)
                    import shutil
                    shutil.move(zip_path, os.path.join(config.ERROR_DIR, os.path.basename(zip_path)))
                    return

                log_action("Programme 1", f"🔓 Extraction de {len(mp3_files)} fichier(s) MP3 depuis l'archive...")
                
                for member in mp3_files:
                    # Extraction individuelle pour éviter de recréer des arborescences complexes indésirables
                    filename = os.path.basename(member)
                    if not filename: 
                        continue
                    
                    target_path = os.path.join(config.WATCH_DIR, filename)
                    
                    # Extraction du contenu du fichier MP3 directement dans le dossier surveillé
                    with zip_ref.open(member) as source, open(target_path, "wb") as target:
                        target.write(source.read())
                    
                    log_action("Programme 1", f"✨ Extrait : {filename}")
                    # Envoi immédiat à la file d'attente
                    self.send_to_queue(target_path)
            
            # Une fois extrait avec succès, on supprime le fichier ZIP d'origine du répertoire surveillé
            os.remove(zip_path)
            log_action("Programme 1", f"🧹 Archive d'origine supprimée : {os.path.basename(zip_path)}")

        except zipfile.BadZipFile:
            log_action("Programme 1", f"❌ Fichier ZIP corrompu ou incomplet : {os.path.basename(zip_path)}", "ERROR")
        except Exception as e:
            log_action("Programme 1", f"Erreur lors du traitement du ZIP : {e}", "ERROR")

def main():
    try:
        connection = pika.BlockingConnection(pika.ConnectionParameters(host=config.RABBITMQ_HOST))
        channel = connection.channel()
        
        if not os.path.exists(config.WATCH_DIR):
            os.makedirs(config.WATCH_DIR)

        log_action("Programme 1", f"👀 Surveillance activée (.mp3, .zip) sur : {config.WATCH_DIR}")

        event_handler = MP3Handler(channel)
        observer = Observer()
        observer.schedule(event_handler, path=config.WATCH_DIR, recursive=False)
        observer.start()

        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            observer.stop()
            log_action("Programme 1", "👋 Arrêt de la surveillance du dossier.")
        
        observer.join()
        connection.close()

    except Exception as e:
        print(f"[ERREUR CRITIQUE] Impossible de démarrer le Watcher : {e}")

if __name__ == '__main__':
    main()