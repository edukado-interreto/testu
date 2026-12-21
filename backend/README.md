# Testu: servilo (`backend/`)

La servilo de [TestU Online](https://www.testu.eu): REST-API por la retfasado
[`../ui/`](../ui/README.md), ensaluta paĝo kaj administrado.

Teknologioj:

- Python 3.14, [Django 5.2](https://docs.djangoproject.com/en/5.2/) kaj
  [Django REST Framework](https://www.django-rest-framework.org)
- [django-allauth](https://docs.allauth.org) kaj
  [dj-rest-auth](https://dj-rest-auth.readthedocs.io) por la kontoj (registriĝo,
  konfirmo de retadreso, nova pasvorto)
- PostgreSQL 14 (**deviga**: kelkaj migradoj uzas SQL specifan al PostgreSQL)
- [Granian](https://github.com/emmett-framework/granian) kiel WSGI-servilo,
  [WhiteNoise](https://whitenoise.readthedocs.io) por la statikaj dosieroj
- [django-anymail](https://anymail.dev) kun propra kliento por EmailLabs
- [uv](https://docs.astral.sh/uv/) por la dependaĵoj, [just](https://just.systems) por
  la taskoj

## Strukturo

| Dosierujo | Enhavo |
| --- | --- |
| `config/settings/` | agordoj: `base.py` (komunaj), `devel.py`, `production.py`, `testing.py` |
| `config/urls.py` | ĉiuj URL-oj kaj la ruteilo de la API |
| `config/static/` | statikaj dosieroj de la projekto (emblemo, CSS de la ensaluta paĝo) |
| `apps/core/` | uzantoj kaj aŭtentigo: modelo `User`, ensaluta paĝo, retmesaĝoj, kliento EmailLabs |
| `apps/exercises/` | la enhavo: ekzercoj, ekzamenoj, respondoj, etikedoj, alŝutoj, signaloj |
| `locale/` | tradukoj gettext (`django.po`, `django.mo`) |
| `tags_available.json` | listo de la proponitaj etikedoj |
| `Containerfile` | bildoj de disvolvado kaj produktado |
| `justfile` | taskoj (lanĉo, migradoj, testoj, tradukoj…) |

### Modeloj

- **`core.User`**: uzanto identigata per sia retadreso (ne per salutnomo), kun kampo
  JSON `data` por kromaj datumoj.
- **`exercises.Exercise`**: ekzerco. Ĝia enhavo (folioj kaj unuoj) estas en la kampo
  JSON `data`; la aliaj kampoj servas por la serĉado (lingvoj, nivelo KER/CEFR, aĝo,
  etikedoj). Publike identigata per longa `lid`, ne per la numero.
- **`exercises.Exam`**: ekzameno, t.e. ekzerco dissendita al lernantoj, kiu povas
  akcepti respondojn.
- **`exercises.Submission`**: respondo al ekzerco aŭ ekzameno, de uzanto aŭ de gasto.
- **`exercises.Tag`**, **`ExerciseReaction`** / **`ExamReaction`** (ŝatoj),
  **`Report`** (raporto pri eraro, sendata al la aŭtoro, aŭ pri misuzo, sendata al la
  administrantoj), **`UploadedFile`** (bildoj kaj sonoj alŝutitaj).

## API

La API estas foliumebla en la retumilo (DRF) ĉe `/api/v1/`.

| Vojo | Enhavo |
| --- | --- |
| `/api/v1/exercises/` | ekzercoj (`POST …/<lid>/like/` por ŝati) |
| `/api/v1/exams/` | ekzamenoj |
| `/api/v1/submissions/` | respondoj (ankaŭ de gastoj) |
| `/api/v1/authors/`, `/api/v1/languages/`, `/api/v1/tags/` | aŭtoroj, lingvoj kaj etikedoj uzataj |
| `/api/v1/reports/` | raportoj pri ekzercoj |
| `/api/v1/upload/` | alŝuto de dosieroj |
| `/api/auth/` | konto (dj-rest-auth): `user/`, `logout/`, `password/reset/`, `password/change/`… |
| `/api/auth/register/` | registriĝo kaj konfirmo de retadreso |
| `/api/auth/user/delete/` | forigo de la propra konto |
| `/auth/login/` | ensaluta paĝo (HTML), vidu sube |
| `/admin/` | administrado de Django |

Sen ensaluto, la API estas nur legebla (`IsAuthenticatedOrReadOnly`). La listoj estas
paĝigitaj per `?limit=` kaj `?offset=`, filtreblaj kaj ordigeblaj.

### Aŭtentigo

La aŭtentigo uzas nur la seancon de Django (`SessionAuthentication`), sen ĵetono nek
JWT:

1. la retfasado sendas la uzanton al `/auth/login/?next=/eo/teach`;
2. `apps.core.views.LoginView` montras la formularon (tradukitan laŭ la kuketo `lang`)
   kaj malfermas la seancon;
3. Django alidirektas al `FRONTEND_URL` + `next`, post kontrolo ke `next` estas loka
   vojo.

Ĉiu peto `POST`, `PUT`, `PATCH` aŭ `DELETE` bezonas la kapon `X-CSRFToken` (el la
kuketo `csrftoken`). En produktado, la kuketoj estas kunhavataj inter
`www.testu.eu` kaj `api.testu.eu` per `COOKIE_DOMAIN`.

## Disvolvado per Docker Compose

Tio estas la plej simpla maniero: vidu la [README de la radiko](../README.md). La ujo
`django` uzas la etapon `development` de la `Containerfile`, muntas ĉi tiun dosierujon
en `/backend` kaj lanĉas `just run`.

Ĉiu recepto de `just` funkcias en la ujo:

```bash
docker compose exec django just test
docker compose exec django just migrations
docker compose exec django just shell
```

La `Makefile` de la radiko havas mallongigojn (`make test`, `make migrate`…).

## Disvolvado sen Docker

Necesas [uv](https://docs.astral.sh/uv/), [just](https://just.systems) kaj alirebla
servilo PostgreSQL. `uv` instalas mem Python 3.14 se ĝi mankas.

```bash
cp .env.example .env
# En .env: POSTGRES_HOST=localhost (kaj POSTGRES_PORT se necese)

just init      # = just install migrate superuser
just run       # migradoj, poste servilo kun reŝargo ĉe http://localhost:8000
```

Ekster virtuala medio, `just` plenumas la komandojn per `uv run`; en aktivigita medio
(aŭ en la ujo), rekte.

Por havi nur PostgreSQL per Docker:

```bash
docker run -d --name testu-postgres -p 5432:5432 \
  -e POSTGRES_USER=testu -e POSTGRES_PASSWORD=zamenhof postgres:14-alpine
```

## Receptoj de `just`

`just` sen argumento listigas ilin.

| Recepto | Efiko |
| --- | --- |
| `just init` | instali, migri kaj krei administranton |
| `just install` | instali la dependaĵojn laŭ `uv.lock` |
| `just update` | ĝisdatigi `uv.lock` |
| `just run` | migri, poste servi per Granian kun aŭtomata reŝargo |
| `just shell` | ŝelo `shell_plus` (modeloj kaj fabrikoj jam importitaj) |
| `just migrate [args]` | apliki la migradojn |
| `just migrations [args]` | krei novajn migradojn |
| `just superuser` | krei administranton |
| `just urls` | listigi ĉiujn URL-ojn |
| `just messages` | eltiri la tradukendajn tekstojn al `locale/*/LC_MESSAGES/django.po` |
| `just compilemessages` | kompili la tradukojn (`.mo`) |
| `just test [args]` | lanĉi pytest |
| `just coverage [args]` | testoj kun HTML-raporto de kovro en `htmlcov/` |
| `just lint` | kontroli per Ruff (lint kaj formato) |
| `just format` | korekti kaj formati per Ruff |
| `just typecheck` | tipkontrolo per Zuban kaj ty |
| `just check` | `lint`, `typecheck` kaj `test`: ĉio, kion kontrolas la CI |

`just messages` kaj `just compilemessages` bezonas GNU gettext (jam en la disvolva
bildo).

## Testoj

La testoj uzas [pytest](https://docs.pytest.org) kun pytest-django kaj
pytest-factoryboy. Ili estas en `apps/*/tests/`; la fabrikoj en `apps/*/factories.py`
kaj la komunaj fiksaĵoj en `apps/conftest.py`.

```bash
just test                          # ĉiuj testoj, kun raporto de kovro
just test apps/core -k login       # elekto
just test --reuse-db               # reuzi la testan datumbazon (pli rapide)
```

La agordoj `config.settings.testing` ne bezonas dosieron `.env`, sed ja servilon
PostgreSQL (defaŭlte `postgres:5432`, uzanto `testu`, pasvorto `testu`; ŝanĝeblaj per
`POSTGRES_HOST`, `POSTGRES_PASSWORD`…). La retmesaĝoj restas en la memoro.

Antaŭ ol puŝi, plenumu `just check`, kaj kontrolu ke neniu migrado mankas:

```bash
DJANGO_SETTINGS_MODULE=config.settings.testing uv run python manage.py makemigrations --check --dry-run
```

## Agordoj

La agordoj estas legataj per [python-decouple](https://github.com/HBNetwork/python-decouple),
el la medio aŭ el `.env`. Se la dosierujo `/run/secrets/` ekzistas (sekretoj de Docker),
ili estas legataj el ĝiaj dosieroj anstataŭe.

| Variablo | Defaŭlto | Signifo |
| --- | --- | --- |
| `DJANGO_SETTINGS_MODULE` | | `config.settings.devel` aŭ `config.settings.production` |
| `SECRET_KEY` | (deviga) | sekreta ŝlosilo de Django |
| `DEBUG` | `False` | sencimiga reĝimo |
| `DJANGO_PORT` | `8000` | haveno de `just run` |
| `ALLOWED_HOSTS` | | permesitaj gastigantoj, apartigitaj per komoj |
| `POSTGRES_DB` | `testu` | nomo de la datumbazo |
| `POSTGRES_USER` | `testu` | uzanto de PostgreSQL |
| `POSTGRES_PASSWORD` | (deviga) | pasvorto de PostgreSQL |
| `POSTGRES_HOST` | `postgres` | gastiganto de PostgreSQL |
| `POSTGRES_PORT` | `5432` | haveno de PostgreSQL |
| `FRONTEND_URL` | malplena (`https://www.testu.eu` en produktado) | adreso de la retfasado, por la alidirektoj post ensaluto |
| `COOKIE_DOMAIN` | malplena (`.testu.eu` en produktado) | domajno de la kuketoj de seanco, CSRF kaj lingvo |
| `CORS_ALLOWED_ORIGINS` | malplena (`FRONTEND_URL` en produktado) | originoj permesitaj de CORS |
| `CORS_ALLOW_ALL_ORIGINS` | `False` | permesi ĉiujn originojn |
| `CORS_ALLOW_CREDENTIALS` | `False` (`True` en produktado) | permesi kuketojn en CORS |
| `CSRF_TRUSTED_ORIGINS` | `http://localhost` | fidindaj originoj por CSRF |
| `EMAIL_BACKEND` | konzolo | `apps.core.mail.backends.emaillabs.EmailBackend` en produktado |
| `EMAILLABS_SMTP_ACCOUNT`, `EMAILLABS_APP_KEY`, `EMAILLABS_SECRET_KEY` | | identigiloj de EmailLabs |
| `DEFAULT_FROM_EMAIL` | `Testu team <testu@ikso.net>` | sendinto de la retmesaĝoj |
| `ADMINS` | | `Nomo <retadreso>`, apartigitaj per komoj: ricevas la erarojn kaj raportojn pri misuzo |
| `SITE_ID` | `1` | `Site` uzata por la ligiloj en la retmesaĝoj |
| `STATIC_ROOT`, `MEDIA_ROOT` | `assets/static/`, `assets/media/` | dosierujoj de la statikaj kaj alŝutitaj dosieroj |

En disvolvado, la retmesaĝoj (konfirmo de konto, nova pasvorto) aperas en la
protokolo de la servilo: `docker compose logs -f django`.

## Produktado

La etapo `production` de la `Containerfile` produktas malgrandan bildon (Alpine, sen
uv, kodo antaŭkompilita, statikaj dosieroj jam kolektitaj):

```bash
docker build -f Containerfile --target production -t testu-django .
```

La bildo:

- servas per Granian sur la haveno **8000** (2 laboristoj), kaj la statikajn dosierojn
  ĉe `/assets/static/`;
- uzas `config.settings.production` (sekuraj kuketoj, CORS kun kuketoj, HTTPS malantaŭ
  prokurilo per `X-Forwarded-Proto`);
- atendas volumon por la alŝutitaj dosieroj en `/assets/media`;
- ruliĝas kiel uzanto `dj` (UID 1030, GID 33, ŝanĝeblaj per `--build-arg USER_ID=…
  GROUP_ID=…`).

La migradoj ne estas aplikataj aŭtomate: plenumu `python manage.py migrate` post ĉiu
deplojo.

La CI ([`.github/workflows/backend.yaml`](../.github/workflows/backend.yaml)) konstruas
kaj publikigas tiun bildon ĉe `ghcr.io` je ĉiu puŝo al `main`.
