export default defineNuxtRouteMiddleware(async (to) => {
  const auth = useAuthStore()
  const localePath = useLocalePath()

  if (!(await auth.check_token())) {
    const route = localePath({ name: "login", query: { next: to.fullPath } })
    return navigateTo(route)
  }
})
