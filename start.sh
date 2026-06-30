docker run -d --name mr_naina_rabbitmq \
  -p 5672:5672 -p 15672:15672 \
  rabbitmq:3-management

python3 python3 p1_watcher.py
python3 python3 p2_extractor.py
python3 python3 p3_sender.py

# Lancement postgre
docker run -d --name mr_naina_postgres \
  -p 5432:5432 \
  -e POSTGRES_USER=itu_user \
  -e POSTGRES_PASSWORD=itu_password \
  -e POSTGRES_DB=gestion_mp3 \
  postgres:15

# installation
pip install fastapi uvicorn python-multipart sqlalchemy

#lancement serveur Web
python3 -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload