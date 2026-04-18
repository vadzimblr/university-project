import { createRouter, createWebHistory } from 'vue-router';
import UploadPage from '@/pages/UploadPage.vue';
import WorkspacePage from '@/pages/WorkspacePage.vue';
import WelcomePage from '@/pages/WelcomePage.vue';
import { useAuthStore } from '@/stores/authStore';

export const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', redirect: '/welcome' },
    { path: '/welcome', name: 'welcome', component: WelcomePage, meta: { public: true } },
    { path: '/upload', name: 'upload', component: UploadPage, meta: { requiresAuth: true } },
    { path: '/doc/:id', name: 'workspace', component: WorkspacePage, meta: { requiresAuth: true } },
  ],
});

router.beforeEach(async (to) => {
  const auth = useAuthStore();
  if (!auth.ready) {
    await auth.init();
  }

  if (to.meta.public) {
    if (auth.authenticated && to.name === 'welcome') {
      return { name: 'upload' };
    }
    return true;
  }

  if (to.meta.requiresAuth && !auth.authenticated) {
    return { name: 'welcome', query: { redirect: to.fullPath } };
  }

  return true;
});
