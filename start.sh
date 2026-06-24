docker run -d --name mr_naina_rabbitmq \
  -p 5672:5672 -p 15672:15672 \
  rabbitmq:3-management

docker run -d --name mr_naina_postgres \
  -p 5432:5432 \
  -e POSTGRES_USER=itu_user \
  -e POSTGRES_PASSWORD=itu_password \
  -e POSTGRES_DB=gestion_mp3 \
  postgres:15