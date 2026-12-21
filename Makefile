django := docker compose exec django

all: run

run:
	docker compose up --build

migrate:
	$(django) just migrate

migrations:
	$(django) just migrations
	just --justfile backend/justfile format

test:
	$(django) just test --reuse-db

superuser:
	$(django) just superuser

urls:
	$(django) just urls

shell:
	$(django) just shell

pdb-shell:
	docker attach testu-django-1

vue:
	docker compose run --rm vue sh -c "npm install && npm run build"
