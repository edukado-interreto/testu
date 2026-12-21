# Testu

**TestU Online** ([www.testu.eu](https://www.testu.eu)) estas senpaga, multlingva
retlerna platformo por krei kvizojn, testojn kaj ekzercojn, ĉefe por lingvolernado.
Ĝi celas instruistojn, trejnistojn kaj iliajn lernantojn. La projekton prizorgas
[E@I](https://www.ikso.net) kun eŭropaj partneroj.

Instruistoj kreas **ekzercojn** (truoplenigo, plurelekto, ordigo, kunigo de bildoj aŭ
sonoj, video kun malfermaj demandoj…), kunigas ilin en **ekzamenojn**, kaj poste
kontrolas la **respondojn** de siaj lernantoj.

## Strukturo de la deponejo

| Dosierujo | Enhavo |
| --- | --- |
| [`backend/`](backend/README.md) | Servilo: Django 5.2 kaj Django REST Framework, Python 3.14, PostgreSQL |
| [`ui/`](ui/README.md) | Retfasado: Nuxt 3, Vue 3, Vuetify 3, Pinia |
| `client/` | Malnova retfasado (Nuxt 2), anstataŭigata de `ui/` |
| `nginx/` | Malnovaj agordoj de Nginx, ne uzataj de Docker Compose |
| `.github/workflows/` | Kontinua integrado (testoj kaj konstruo de la bildo de la servilo) |
| `docker-compose.yaml`, `Makefile` | Disvolva medio |

Ĉiu parto havas sian propran README kun la detaloj.

## Arkitekturo

```
retumilo ──► Nuxt (ui/, haveno 3000)
               │  /api, /auth, /admin, /assets, /__debug__
               └──────────────► Django (backend/, haveno 8000) ──► PostgreSQL
```

En disvolvado, Nuxt plusendas (prokuras) la vojojn de la servilo al Django: ĉio estas
alirebla ĉe la sama adreso, `http://localhost`.

En produktado la du partoj estas sur malsamaj subdomajnoj: `www.testu.eu` (Nuxt) kaj
`api.testu.eu` (Django). Ili kunhavas la kuketojn de seanco, CSRF kaj lingvo per la
domajno `.testu.eu`.

La aŭtentigo uzas nur la seancon de Django (neniu JWT nek ĵetono). La ensaluta paĝo
estas servata de Django ĉe `/auth/login/`; Nuxt alidirektas tien kaj Django revenigas
la uzanton al la paĝo de Nuxt indikita per `?next=`.

## Instalado per Docker Compose

### Antaŭkondiĉoj

- Docker kun la kromaĵo Compose (aŭ Podman kun `podman compose`)
- `make` (nedeviga: la komandoj de la `Makefile` estas mallongigoj de `docker compose`)
- liberaj havenoj **80** (Nuxt), **8000** (Django) kaj **24678** (HMR de Vite)

### Unua lanĉo

```bash
# 1. Agordaj dosieroj
cp .env.example .env
cp backend/.env.example backend/.env

# 2. Konstrui kaj lanĉi ĉiujn servojn (Django, PostgreSQL, Nuxt)
make run            # = docker compose up --build

# 3. En alia terminalo: krei administranton
make superuser
```

Je ĉiu lanĉo Django aplikas la migradojn, poste servas per Granian kun aŭtomata
reŝargo. La servo `vue` instalas la npm-pakaĵojn kaj lanĉas `npm run dev`; la unua
lanĉo do daŭras iom.

Poste:

- retejo: <http://localhost>
- administrado de Django: <http://localhost/admin/>
- foliumebla API: <http://localhost/api/v1/>
- Django rekte, sen Nuxt: <http://localhost:8000>

### Servoj de Docker Compose

| Servo | Bildo | Rolo |
| --- | --- | --- |
| `django` | konstruita el `backend/Containerfile` (etapo `development`) | API kaj ensaluta paĝo, kodo muntita el `./backend` |
| `postgres` | `postgres:14-alpine` | datumbazo, datumoj en `.docker/volumes/postgresql/data` |
| `vue` | `node:22-alpine` | disvolva servilo de Nuxt, kodo muntita el `./ui` |

La alŝutitaj dosieroj (`backend/assets/`) estas konservataj en `.assets/`.

### Agordaj dosieroj

- **`.env`** (radiko): variabloj por Docker Compose, ekz. `VUE_PORT` (haveno de Nuxt
  en la ujo) kaj `DJANGO_PORT`.
- **`backend/.env`**: agordoj de Django kaj de PostgreSQL (`SECRET_KEY`,
  `POSTGRES_PASSWORD`, `ALLOWED_HOSTS`…). Vidu [backend/README.md](backend/README.md)
  por la plena listo.

Neniu el tiuj dosieroj estas en Git: ne enmetu sekretojn en la `*.example`.

## Ĉiutaga disvolvado

La `Makefile` plenumas la komandojn en la ujo `django`, kiu devas jam funkcii
(`make run`):

| Komando | Efiko |
| --- | --- |
| `make run` | konstrui kaj lanĉi ĉiujn servojn |
| `make migrate` | apliki la migradojn |
| `make migrations` | krei novajn migradojn, poste formati ilin per Ruff (bezonas `uv` kaj `just` ekster la ujo) |
| `make test` | lanĉi la testojn de la servilo |
| `make superuser` | krei administranton |
| `make shell` | Python-ŝelo de Django (`shell_plus`) |
| `make urls` | listigi ĉiujn URL-ojn de Django |
| `make vue` | produktada konstruo de la retfasado |
| `make pdb-shell` | aliĝi al la ujo `django` por uzi `breakpoint()` (eliri per `Ctrl+P Ctrl+Q`) |

Ĉiu alia tasko de la servilo estas recepto de [`just`](https://just.systems):

```bash
docker compose exec django just            # listigi la receptojn
docker compose exec django just check      # lint + tipkontrolo + testoj, kiel la CI
```

La protokoloj de unu servo: `docker compose logs -f django` (aŭ `vue`, `postgres`).

Por labori ekster Docker, vidu la sekciojn pri tio en [backend/README.md](backend/README.md)
kaj [ui/README.md](ui/README.md).

## Tradukoj

La interfaco ekzistas en 15 lingvoj: ĉeĥa, kimra, germana, malsuprasoraba, angla,
esperanto, hispana, franca, irlanda, hungara, litova, pola, rusa, slovaka kaj ukraina.
La listo de lingvoj devas resti sama en tri lokoj:

- `ui/i18n/i18n.config.ts` kaj la tradukoj `ui/i18n/locales/*.json` (retfasado),
- `LANGUAGES` en `backend/config/settings/base.py` kaj la dosieroj
  `backend/locale/*/LC_MESSAGES/django.po` (ensaluta paĝo, retmesaĝoj),
- la variablo `locales` en `backend/justfile`.

## Kodstilo

- Python: [Ruff](https://docs.astral.sh/ruff/) (lint kaj formatado), tipkontrolo per
  Zuban kaj ty. Vidu `backend/pyproject.toml`.
- JavaScript, TypeScript, Vue, JSON: [Biome](https://biomejs.dev) (`biome.json`):
  2 spacoj, sen punktokomoj, linioj ĝis 88 signoj.
- Ĝeneralaj reguloj por redaktiloj: `.editorconfig`.

La mesaĝoj de enmetoj (commits) sekvas la
[Conventional Commits](https://www.conventionalcommits.org): `feat(ui): …`,
`fix(auth): …`, `build(backend): …`.

## Kontinua integrado kaj eldonado

La laborfluo [`.github/workflows/backend.yaml`](.github/workflows/backend.yaml) ruliĝas
je ĉiu ŝanĝo en `backend/`:

1. Ruff, Zuban, ty, kontrolo de mankantaj migradoj kaj pytest (kun PostgreSQL);
2. konstruo de la produktada bildo (`backend/Containerfile`, etapo `production`).

Sur la branĉo `main`, la bildo estas publikigata ĉe
`ghcr.io/<posedanto>/<deponejo>/django`, kun la etikedoj `latest`, la dato kaj la
haketo de la enmeto.

## Permesilo

[GNU Affero General Public License v3.0](LICENSE).
