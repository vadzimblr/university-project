<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue';
import { useAuthStore } from '@/stores/authStore';

const auth = useAuthStore();
const displayName = computed(() => auth.displayName || 'Пользователь');
const initials = computed(() => {
  const value = displayName.value.trim();
  if (!value) return 'U';
  const parts = value.split(/\s+/).slice(0, 2);
  return parts.map((part) => part[0]?.toUpperCase()).join('');
});

const menuOpen = ref(false);
const rootRef = ref<HTMLElement | null>(null);

const accountUrl = computed(() => {
  const base = (import.meta.env.VITE_KEYCLOAK_URL as string | undefined) ?? '';
  const realm = (import.meta.env.VITE_KEYCLOAK_REALM as string | undefined) ?? '';
  if (!base || !realm) return '';
  return `${base.replace(/\/$/, '')}/realms/${realm}/account`;
});

const hasAccountLink = computed(() => accountUrl.value.length > 0);

function toggleMenu() {
  menuOpen.value = !menuOpen.value;
}

function closeMenu() {
  menuOpen.value = false;
}

function logout() {
  closeMenu();
  auth.logout();
}

function onDocClick(event: MouseEvent) {
  if (!rootRef.value) return;
  if (rootRef.value.contains(event.target as Node)) return;
  closeMenu();
}

onMounted(() => {
  document.addEventListener('click', onDocClick);
});

onBeforeUnmount(() => {
  document.removeEventListener('click', onDocClick);
});
</script>

<template>
  <div v-if="auth.authenticated" ref="rootRef" class="relative">
    <button
      class="group flex items-center gap-3 rounded-xl border border-slate-200 bg-white/80 px-4 py-2 shadow-sm transition hover:border-slate-300 hover:bg-white"
      @click.stop="toggleMenu"
    >
      <div class="flex h-8 w-8 items-center justify-center rounded-full bg-slate-200 text-xs font-semibold text-slate-600">
        {{ initials }}
      </div>
      <div class="text-left">
        <div class="text-[10px] font-semibold uppercase tracking-[0.18em] text-slate-400">аккаунт</div>
        <div class="text-sm font-semibold text-slate-700">{{ displayName }}</div>
      </div>
      <span class="ml-2 text-xs text-slate-400" :class="menuOpen ? 'rotate-180' : ''">▾</span>
    </button>

    <transition name="fade-menu">
      <div
        v-if="menuOpen"
        class="absolute right-0 top-full z-20 mt-3 w-64 rounded-xl border border-slate-200 bg-white p-3 shadow-xl"
        @click.stop
      >
        <p class="text-[11px] font-semibold uppercase tracking-[0.2em] text-slate-400">Профиль</p>
        <p class="mt-2 text-sm font-semibold text-slate-700">{{ displayName }}</p>
        <div class="my-3 h-px bg-slate-100"></div>
        <a
          v-if="hasAccountLink"
          :href="accountUrl"
          target="_blank"
          rel="noopener"
          class="block rounded-lg px-3 py-2 text-sm font-medium text-slate-600 transition hover:bg-slate-50"
        >
          Аккаунт Keycloak
        </a>
        <button
          class="mt-2 w-full rounded-lg border border-slate-200 px-3 py-2 text-sm font-semibold text-slate-600 transition hover:bg-slate-50"
          @click="logout"
        >
          Выйти
        </button>
      </div>
    </transition>
  </div>
</template>
