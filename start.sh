docker run -d --name mr_naina_rabbitmq \
  -p 5672:5672 -p 15672:15672 \
  rabbitmq:3-management

python3 display_log.py
python3 p4_cleaner
python3 p3_sender.py
python3 p2_extractor.py
python3 p1_watcher.py


# installation
pip install fastapi uvicorn python-multipart sqlalchemy
pip install pika mutagen requests fastapi uvicorn sqlalchemy
pip3 install watchdog

#lancement serveur Web
python3 -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload