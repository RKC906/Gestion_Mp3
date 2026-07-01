#!/bin/bash

# --- CONFIGURATION (Modifie ces chemins selon ton installation) ---
DB_PATH="/home/itu/S6/Mr_Naina/Gestion_Mp3/web_backend/playlist_manager.db"
WATCH_DIR="/home/itu/S6/Mr_Naina/Gestion_Mp3/musique_mp3"
EXTRACT_DIR="/tmp/extracted_music"
ERROR_DIR="musique_erreurs"

echo "🚀 Début de la procédure de réinitialisation..."

# 1. Arrêt des processus Python
echo "🛑 Arrêt des processus..."
pkill -f p1_watcher_2.py
pkill -f p2_extractor_2.py
pkill -f p3_sender.py
pkill -f p4_cleaner.py
sleep 2

# 2. Purge des files d'attente RabbitMQ
# Assure-toi que rabbitmqadmin est installé
echo "🧹 Purge des files d'attente RabbitMQ..."
rabbitmqadmin purge queue name=queue_nouveaux_fichiers
rabbitmqadmin purge queue name=queue_metadonnees
rabbitmqadmin purge queue name=queue_cleanup

# 3. Suppression de la base de données
if [ -f "$DB_PATH" ]; then
    echo "🗑️ Suppression de la base de données..."
    rm "$DB_PATH"
else
    echo "⚠️ Base de données introuvable, passage à l'étape suivante."
fi

# 4. Nettoyage des dossiers de travail
echo "📁 Nettoyage des dossiers..."
rm -rf "$WATCH_DIR"/*
rm -rf "$EXTRACT_DIR"/*
rm -rf "$ERROR_DIR"/*

echo "✅ Système réinitialisé avec succès !"
echo "👉 Pense à relancer ton backend API avant de redémarrer les scripts."