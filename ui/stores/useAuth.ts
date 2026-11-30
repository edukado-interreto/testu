import { StorageSerializers, useLocalStorage } from "@vueuse/core"

const AS_OBJECT = { serializer: StorageSerializers.object }

export const useAuthStore = defineStore("auth", () => {
  const { apiBase } = useRuntimeConfig().public
  const client = useBackendFetch("/api/auth/")

  const create =
    (method: "get" | "post") =>
    async <T>(url: string, options?: Record<string, any>): Promise<T> => {
      return await client(url, { method, ...options })
    }

  const $auth = { get: create("get"), post: create("post") }

  // STORE
  const user: Ref<User | null> = useLocalStorage("user", null, AS_OBJECT)

  // GETTERS
  const logged_in = computed<boolean>(() => user.value !== null)

  // Django login page (backend: apps.core.views.LoginView). It opens the
  // session then redirects to `next`, a path of this app.
  const login_url = (query: Record<string, string> = {}) => {
    const params = new URLSearchParams(query).toString()
    return `${apiBase}/auth/login/${params ? `?${params}` : ""}`
  }

  // ACTIONS
  const $reset = () => {
    user.value = null
  }

  const check_token = async (): Promise<boolean> => {
    try {
      const data = await $auth.get<User>("user/")
      user.value = data
      return true
    } catch {
      $reset()
      return false
    }
  }

  const logout = async () => {
    const { detail } = await $auth.post<LogoutResponse>("logout/")
    $reset()
    useToasts().success(detail)
  }
  const reset_password_send = async (email: string) => {
    const body = { email }
    const { detail } = await $auth.post<LogoutResponse>("password/reset/", { body })
    return detail
  }
  const reset_password = async (uid: string, token: string, password: string) => {
    const { detail } = await $auth.post<LogoutResponse>("password/reset/confirm/", {
      body: { uid, token, new_password1: password, new_password2: password },
    })
    return detail
  }

  return {
    $reset,
    check_token,
    logged_in,
    login_url,
    logout,
    user,
    reset_password,
    reset_password_send,
  }
})
