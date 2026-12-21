# Testu: retfasado (`ui/`)

La retfasado de [TestU Online](https://www.testu.eu): aplikaĵo
[Nuxt 3](https://nuxt.com) skribita en Vue 3 kaj TypeScript. Ĝi anstataŭigas la
malnovan aplikaĵon Nuxt 2 de la dosierujo `client/`.

Ĉefaj bibliotekoj:

- [Vuetify 3](https://vuetifyjs.com) kaj la piktogramoj Material Design Icons
- [Pinia](https://pinia.vuejs.org) por la stato (aŭtentigo, sciigoj)
- [@nuxtjs/i18n](https://i18n.nuxtjs.org) por la tradukoj
- [VueUse](https://vueuse.org), `canvas-confetti`, `@dragdroptouch/drag-drop-touch`
  (ŝovi kaj demeti per tuŝekrano)

La datumoj venas de la API de Django, vidu [`../backend/`](../backend/README.md).

## Lanĉi per Docker Compose (rekomendita)

El la radiko de la deponejo:

```bash
make run    # aŭ: docker compose up --build
```

La servo `vue` (bildo `node:22-alpine`) muntas ĉi tiun dosierujon, plenumas
`npm install && npm run dev` kaj estas alirebla ĉe <http://localhost>. La ŝanĝoj en la
kodo aperas tuj danke al HMR (haveno 24678).

Por plenumi alian npm-komandon en la ujo:

```bash
docker compose exec vue npm run ts
docker compose exec vue npm install <pakaĵo>
```

## Lanĉi sen Docker

Necesas Node.js 22.

```bash
npm install
npm run dev     # http://localhost:3000
```

La disvolva prokurilo plusendas `/api`, `/auth`, `/admin`, `/assets` kaj `/__debug__`
al `http://django:8000` (vidu `nuxt.config.ts`). Tiu nomo ekzistas nur en la reto de
Docker Compose: ekster ĝi, aŭ ŝanĝu `DJANGO_HOST` en `nuxt.config.ts` (ekz. al
`http://localhost:8000`), aŭ aldonu `django` al `/etc/hosts`.

## npm-komandoj

| Komando | Efiko |
| --- | --- |
| `npm run dev` | disvolva servilo kun HMR |
| `npm run build` | produktada konstruo por Netlify (Nitro-antaŭagordo `netlify`) |
| `npm run generate` | statika retejo (antaŭbildigo de ĉiuj paĝoj) |
| `npm run prerender` | konstruo kun antaŭbildigo |
| `npm run preview` | loke provi la produktadan konstruon |
| `npm run ts` | tipkontrolo per `vue-tsc` |

`npm install` ankaŭ plenumas `nuxt prepare`, kiu generas la tipojn en `.nuxt/`.

## Strukturo

| Dosierujo / dosiero | Enhavo |
| --- | --- |
| `pages/` | paĝoj kaj vojoj (ruteado laŭ la dosieroj de Nuxt) |
| `components/` | Vue-komponantoj, aŭtomate importataj |
| `composables/` | reuzeblaj funkcioj `use…`, aŭtomate importataj |
| `stores/` | Pinia-memoroj: `useAuth` (uzanto, ensaluto) kaj `useToasts` (sciigoj) |
| `plugins/` | `apiFetch.ts` (kliento de la API) kaj `vuetify.ts` (koloroj kaj tradukoj de Vuetify) |
| `middleware/` | `authenticated.ts`: alidirektas al la ensaluto se la uzanto ne estas ensalutinta |
| `layouts/` | ĝenerala aranĝo de la paĝoj |
| `i18n/` | agordoj de la lingvoj kaj tradukoj JSON |
| `assets/` | SCSS (`testu.scss`, variabloj de Vuetify) kaj bildetoj de la ekzerctipoj |
| `public/` | statikaj dosieroj servataj ĉe `/` (favikono, bildoj de la gvidilo, partneroj) |
| `data/` | statikaj datumoj (lingvoj, disponeblaj etikedoj) |
| `types.ts`, `utils/` | komunaj tipoj kaj helpfunkcioj |

### Ĉefaj paĝoj

| Vojo | Paĝo |
| --- | --- |
| `/` | serĉado de ekzercoj |
| `/editor` | redaktilo de ekzerco |
| `/exercise/[id]` | fari ekzercon |
| `/exam-editor` | krei aŭ redakti ekzamenon kaj vidi ĝiajn respondojn |
| `/exam/[id]` | fari ekzamenon (ankaŭ por gastoj) |
| `/review/[id]` | kontroli la respondojn de ekzameno |
| `/learn` | la respondoj senditaj de la uzanto (lernanto) |
| `/teach` | la ekzercoj kaj ekzamenoj de la uzanto (instruisto) |
| `/login`, `/signup`, `/verify/[key]`, `/reset-password` | konto |
| `/guide`, `/why`, `/about`, `/terms`, `/privacy` | informaj paĝoj |

Ĉiuj vojoj komenciĝas per la lingva kodo, ekz. `/eo/editor`.

### Ekzercoj

Ekzerco konsistas el **folioj** (`SheetEditor`, `SheetReview`), kiuj enhavas
**unuojn**. Ĉiu tipo de unuo havas sian komponanton `Unit…`:

- `UnitOpenAnswer`, `UnitOpenAnswerTextField`: malfermaj respondoj, truoplenigo;
- `UnitMultipleChoice`, `UnitMultipleChoiceCheckbox`: plurelekto;
- `UnitPairing`: ordigo kaj kunigo (tekstoj, bildoj, sonoj);
- `UnitDefault`: rezervo por nekonata tipo.

La komuna logiko estas en `composables/useUnitComponent.ts`, kaj la riĉa enhavo
(bildoj, sonoj, videoj en la teksto) en `RichContent*`.

## Komunikado kun la servilo

Ĉiuj petoj iras tra `useBackendFetch` (`composables/useBackendFetch.ts`), kiu:

- prefiksas la URL per `apiBase` (malplena en disvolvado, `https://api.testu.eu` en
  produktado);
- sendas la kuketojn (`credentials: "include"`), kaj dum SSR plusendas tiujn de la
  envenanta peto;
- aldonas la kapon `X-CSRFToken` el la kuketo `csrftoken`, kiun Django postulas por
  `POST`, `PUT`, `PATCH` kaj `DELETE`;
- aldonas la kapon `Accept-Language` laŭ la nuna lingvo.

Por la API `/api/v1/`, uzu:

```ts
// en komponanto, kun reaktiva stato (useFetch)
const { data } = await useApiFetch<Exercise[]>("exercises/")

// por simpla peto (ekz. en funkcio)
const { $api } = useNuxtApp()
await $api("reports/", { method: "POST", body: report })
```

### Aŭtentigo

La aŭtentigo uzas nur la seancon de Django. La ensaluta paĝo estas servata de Django
(`/auth/login/?next=/eo/teach`); post ensaluto, Django revenigas la uzanton al la vojo
`next`. La memoro `useAuth` kontrolas la seancon per `GET /api/auth/user/` kaj konservas
la uzanton en `localStorage`. La aliaj kontaj agoj (elsaluto, nova pasvorto) uzas
`/api/auth/`.

## Tradukoj

La lingvoj estas difinitaj en `i18n/i18n.config.ts`, la tradukoj en
`i18n/locales/<kodo>.json`. La tradukoj ŝargiĝas nur kiam necesas (`lazy`). Se ŝlosilo
mankas, la aplikaĵo uzas la anglan, poste esperanton (la slovaka kaj la ĉeĥa unue
rezervas unu la alian).

La elektita lingvo estas konservata en la kuketo `lang`, kiun legas ankaŭ Django por la
ensaluta paĝo.

Por aldoni lingvon:

1. aldoni ĝin al `LOCALES` en `i18n/i18n.config.ts` kaj krei `i18n/locales/<kodo>.json`;
2. aldoni ĝin al `LANGUAGES` en `backend/config/settings/base.py` kaj al `locales` en
   `backend/justfile`, poste plenumi `just messages` en la servilo.

## Agordoj

La agordoj de `runtimeConfig` povas esti ŝanĝitaj per mediaj variabloj, sen nova
konstruo:

| Variablo | Signifo |
| --- | --- |
| `NUXT_PUBLIC_API_BASE` | adreso de Django, ekz. `https://api.testu.eu` (malplena: sama origino) |
| `NUXT_PUBLIC_I18N_DETECT_BROWSER_LANGUAGE_COOKIE_DOMAIN` | domajno de la kuketo `lang`, ekz. `.testu.eu` en produktado |
| `NUXT_PUBLIC_I18N_DETECT_BROWSER_LANGUAGE_COOKIE_SECURE` | `true` en produktado |

## Kodstilo

La kodo estas formatata per [Biome](https://biomejs.dev), laŭ `biome.json` en la radiko
de la deponejo:

```bash
npx @biomejs/biome check --write ui/
```

Preferu la Composition API kun `<script setup lang="ts">` por novaj komponantoj.
