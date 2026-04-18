import { useAuthStore } from '@/stores/authStore';

export async function authFetch(input: RequestInfo | URL, init: RequestInit = {}) {
  const auth = useAuthStore();
  if (!auth.ready) {
    await auth.init();
  }

  const accessToken = await auth.ensureFreshToken();
  const headers = new Headers(init.headers ?? {});
  if (accessToken) {
    headers.set('Authorization', `Bearer ${accessToken}`);
  }

  return fetch(input, { ...init, headers });
}
