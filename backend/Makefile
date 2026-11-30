django := poetry run python manage.py

init:
	poetry install
	$(django) migrate
	$(django) createsuperuser

runserver:
	@$(django) migrate && $(django) runserver ${DJANGO_PORT}

run:
	@$(django) migrate && gunicorn config.wsgi:application --bind 0.0.0.0:${DJANGO_PORT} --workers 3 --timeout 3000

shell:
	@$(django) shell_plus

migrate:
	@$(django) migrate

migrations:
	@$(django) makemigrations

superuser:
	@$(django) createsuperuser

urls:
	@$(django) show_urls

LOCALES := cs cy de dsb en eo es fr ga hu lt pl ru sk uk

messages:
	@$(django) makemessages $(addprefix -l ,$(LOCALES)) --no-obsolete --ignore=assets

compilemessages:
	@$(django) compilemessages --ignore=.venv
