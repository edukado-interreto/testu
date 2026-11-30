import { defaultLocale, locales } from "./i18n.config"
import type { Strategies } from "@nuxtjs/i18n"

export default {
  locales,
  defaultLocale,
  detectBrowserLanguage: {
    alwaysRedirect: true,
    cookieKey: "lang", // django.conf.settings.LANGUAGE_COOKIE_NAME
    useCookie: true,
    // Shared with Django (login page) in production:
    // NUXT_PUBLIC_I18N_DETECT_BROWSER_LANGUAGE_COOKIE_DOMAIN=.testu.eu
    // NUXT_PUBLIC_I18N_DETECT_BROWSER_LANGUAGE_COOKIE_SECURE=true
    cookieDomain: null,
    cookieSecure: false,
  },
  lazy: true,
  strategy: "prefix" as Strategies, // testu.eu/en/
  bundle: {
    // silent a deprecation warning
    optimizeTranslationDirective: false,
  },
}
