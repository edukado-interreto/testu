// $fetch for the Django backend, which is on another origin in production
// (www.testu.eu -> api.testu.eu). Authentication is the Django session cookie:
// - credentials: "include" lets the browser send cookies cross-origin,
// - during SSR, the cookies of the incoming request are forwarded,
// - the CSRF token (cookie `csrftoken`) is sent as the X-CSRFToken header,
//   required by Django for unsafe requests (POST, PUT, PATCH, DELETE).
export const useBackendFetch = (path: string) => {
  const { apiBase } = useRuntimeConfig().public
  const { locale } = useNuxtApp().$i18n
  const csrfCookie = useCookie<string | null>("csrftoken")

  // Read at request time on the client: Django rotates the token at login.
  const csrfToken = () =>
    import.meta.client
      ? document.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/)?.[1]
      : csrfCookie.value

  return $fetch.create({
    baseURL: `${apiBase}${path}`,
    credentials: "include",
    headers: import.meta.server ? useRequestHeaders(["cookie"]) : undefined,
    onRequest({ options }) {
      options.headers.set("Accept-Language", locale.value)
      const token = csrfToken()
      if (token) options.headers.set("X-CSRFToken", token)
    },
  })
}
