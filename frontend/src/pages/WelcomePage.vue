<script setup lang="ts">
import { computed } from 'vue';
import { useRoute } from 'vue-router';
import { useAuthStore } from '@/stores/authStore';

const auth = useAuthStore();
const route = useRoute();
const redirectPath = computed(() =>
  typeof route.query.redirect === 'string' ? route.query.redirect : undefined,
);

const isBusy = computed(() => auth.initializing);

function loginGoogle() {
  auth.loginWithGoogle(redirectPath.value);
}

function register() {
  auth.register(redirectPath.value);
}

function login() {
  auth.login(redirectPath.value);
}
</script>

<template>
  <main class="page-fade mx-auto flex min-h-screen w-full max-w-6xl flex-col gap-8 px-4 py-10 lg:px-6">
    <section class="comic-card halftone p-8">
      <div class="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
        <div class="max-w-2xl">
          <p class="reader-chip uppercase tracking-[0.3em]">Storybook AI Studio</p>
          <h1 class="comic-title mt-4 text-3xl font-semibold md:text-4xl">
            Автоматическая визуализация художественных рассказов
          </h1>
          <p class="mt-3 text-slate-600">
            Авторизация через Google или локальный аккаунт для доступа к инструментам разметки и утверждения сцен.
          </p>
        </div>

        <div class="mt-6 flex flex-col gap-3 md:mt-0 md:min-w-[240px]">
          <button class="kaboom-btn w-full" :disabled="isBusy" @click="loginGoogle">
            Войти через Google
          </button>
          <button
            class="w-full rounded-xl border border-slate-200 bg-white px-4 py-2 text-sm font-semibold text-slate-700 shadow-sm transition hover:bg-slate-50"
            :disabled="isBusy"
            @click="register"
          >
            Создать аккаунт
          </button>
          <button class="text-sm font-medium text-slate-500 underline-offset-4 hover:underline" @click="login">
            Уже есть аккаунт? Войти
          </button>
        </div>
      </div>
      <p v-if="auth.error" class="mt-4 text-sm text-red-600">{{ auth.error }}</p>
    </section>

    <section class="grid gap-4 md:grid-cols-3">
      <div class="comic-card bg-white p-6">
        <p class="text-xs font-semibold uppercase tracking-[0.2em] text-emerald-700">Шаг 1</p>
        <h2 class="comic-title mt-3 text-xl">Загрузка истории</h2>
        <p class="mt-2 text-sm text-slate-600">
          Выберите PDF и диапазон страниц, чтобы начать разметку сцен.
        </p>
      </div>
      <div class="comic-card bg-white p-6">
        <p class="text-xs font-semibold uppercase tracking-[0.2em] text-emerald-700">Шаг 2</p>
        <h2 class="comic-title mt-3 text-xl">Редактура сцен</h2>
        <p class="mt-2 text-sm text-slate-600">
          Уточняйте границы сцен, объединяйте и подтверждайте финальную структуру.
        </p>
      </div>
      <div class="comic-card bg-white p-6">
        <p class="text-xs font-semibold uppercase tracking-[0.2em] text-emerald-700">Шаг 3</p>
        <h2 class="comic-title mt-3 text-xl">Иллюстрации</h2>
        <p class="mt-2 text-sm text-slate-600">
          Получайте изображения на основе утвержденных сцен и готовьте историю к визуализации.
        </p>
      </div>
    </section>
  </main>
</template>
