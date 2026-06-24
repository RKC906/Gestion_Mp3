import logging

LOG_FILE = "app_desktop.log"

def setup_logger(program_name):
    """Configure un logger spécifique pour chaque programme partageant le même fichier."""
    logger = logging.getLogger(program_name)
    
    if not logger.handlers:
        logger.setLevel(logging.INFO)
        
        # Format demandé : Nom du Programme - Heure : Message
        formatter = logging.Formatter('%(name)s - %(asctime)s : %(message)s', datefmt='%Hh%M')
        
        # Gestion de l'écriture dans le fichier texte
        file_handler = logging.FileHandler(LOG_FILE, encoding='utf-8')
        file_handler.setFormatter(formatter)
        
        # Affichage simultané dans le terminal
        stream_handler = logging.StreamHandler()
        stream_handler.setFormatter(formatter)
        
        logger.addHandler(file_handler)
        logger.addHandler(stream_handler)
        
    return logger