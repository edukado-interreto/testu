import i18n from "./i18n/nuxti18n"

const DJANGO_HOST = "http://django:8000"
const BACKEND_URLS = ["api", "admin", "assets", "auth", "__debug__"]
const devProxy = Object.fromEntries(
  // {"/api": "http://django:8000/api", …}
  BACKEND_URLS.map((url) => [`/${url}`, `${DJANGO_HOST}/${url}`])
)

export default defineNuxtConfig({
  build: { transpile: ["vuetify"] },
  compatibilityDate: "2025-09-06",
  css: [
    "vuetify/lib/styles/main.sass",
    "@/assets/vuetify/settings.scss",
    "@mdi/font/css/materialdesignicons.min.css",
    "@/assets/testu.scss",
  ],
  devtools: { enabled: false },
  i18n,
  modules: ["@nuxtjs/i18n", "@pinia/nuxt"],
  nitro: {
    devProxy,
    // Backend pages (e.g. the Django login page) are not part of this app:
    // the crawler must not follow links to them when apiBase is relative.
    prerender: { ignore: BACKEND_URLS.map((url) => `/${url}/`) },
  },
  runtimeConfig: { public: { apiBase: "" } }, // or NUXT_PUBLIC_API_BASE
})
