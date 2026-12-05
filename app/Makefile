.PHONY: up up-b up-d down down-v reset logs ps

up:
	docker compose up

up-b:
	docker compose up --build

up-d:
	docker compose up -d

down:
	docker compose down

down-v:
	docker compose down -v

# Delete the local PostgreSQL and pgAdmin data folders.
reset: down-v
	rm -rf ./postgres_data ./pgadmin_data

logs:
	docker compose logs -f

ps:
	docker compose ps -a
