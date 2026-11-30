<script setup lang="ts">
// Login is a Django page (backend: apps.core.views.LoginView) that opens the
// session with a plain form POST. This route only forwards to it, keeping the
// query (?next=, ?verified, ?reset) so `localePath({ name: "login" })` works.
const route = useRoute()

const query: Record<string, string> = {}
for (const [key, value] of Object.entries(route.query)) {
  query[key] = (Array.isArray(value) ? value[0] : value) ?? ""
}
if (!query.next && route.redirectedFrom) query.next = route.redirectedFrom.fullPath

await navigateTo(useAuthStore().login_url(query), { external: true, replace: true })
</script>

<template>
  <div />
</template>
