export default defineNuxtPlugin(() => {
  const $apiFetch = useBackendFetch("/api/v1/")

  // Use with: const { $api, $apiFetch } = useNuxtApp()
  return {
    provide: { api: $apiFetch, apiFetch: $apiFetch.raw },
  }
})
