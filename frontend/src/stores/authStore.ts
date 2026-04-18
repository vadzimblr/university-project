import Keycloak from 'keycloak-js';
import { defineStore } from 'pinia';
import { computed, ref } from 'vue';
import { clearAuthArtifactsFromUrl } from '@/utils/clearAuthUrl';

type AuthProfile = {
  name?: string;
  username?: string;
  email?: string;
};

const keycloakConfig = {
  url: import.meta.env.VITE_KEYCLOAK_URL as string | undefined,
  realm: import.meta.env.VITE_KEYCLOAK_REALM as string | undefined,
  clientId: import.meta.env.VITE_KEYCLOAK_CLIENT_ID as string | undefined,
};

const keycloak =
  keycloakConfig.url && keycloakConfig.realm && keycloakConfig.clientId
    ? new Keycloak({
        url: keycloakConfig.url,
        realm: keycloakConfig.realm,
        clientId: keycloakConfig.clientId,
      })
    : null;

let initPromise: Promise<boolean> | null = null;

export const useAuthStore = defineStore('auth', () => {
  const ready = ref(false);
  const initializing = ref(false);
  const authenticated = ref(false);
  const token = ref<string | null>(null);
  const profile = ref<AuthProfile | null>(null);
  const error = ref<string | null>(null);

  const displayName = computed(
    () => profile.value?.name || profile.value?.username || profile.value?.email || '',
  );

  function syncState() {
    authenticated.value = Boolean(keycloak?.authenticated);
    token.value = keycloak?.token ?? null;
    const parsed = keycloak?.tokenParsed as Record<string, unknown> | undefined;
    profile.value = parsed
      ? {
          name: (parsed.name as string | undefined) ?? undefined,
          username: (parsed.preferred_username as string | undefined) ?? undefined,
          email: (parsed.email as string | undefined) ?? undefined,
        }
      : null;
  }

  function buildRedirectUri(path?: string) {
    const base = window.location.origin;
    if (!path) return `${base}/upload`;
    return new URL(path, base).toString();
  }

  async function init() {
    if (ready.value) return authenticated.value;
    if (initPromise) return initPromise;
    initializing.value = true;
    error.value = null;

    initPromise = (async () => {
      if (!keycloak) {
        error.value = 'Keycloak env vars are missing in frontend configuration.';
        ready.value = true;
        initializing.value = false;
        return false;
      }

      keycloak.onAuthSuccess = syncState;
      keycloak.onAuthRefreshSuccess = syncState;
      keycloak.onAuthLogout = () => {
        authenticated.value = false;
        token.value = null;
        profile.value = null;
      };
      keycloak.onTokenExpired = async () => {
        try {
          await keycloak.updateToken(30);
          syncState();
        } catch {
          authenticated.value = false;
          token.value = null;
        }
      };

      const ok = await keycloak.init({
        onLoad: 'check-sso',
        pkceMethod: 'S256',
        checkLoginIframe: false,
        responseMode: 'query',
        silentCheckSsoRedirectUri: `${window.location.origin}/silent-check-sso.html`,
      });

      authenticated.value = ok;
      token.value = keycloak.token ?? null;
      if (ok) {
        syncState();
      }

      clearAuthArtifactsFromUrl();
      setTimeout(clearAuthArtifactsFromUrl, 0);

      ready.value = true;
      initializing.value = false;
      return ok;
    })();

    return initPromise;
  }

  async function ensureFreshToken() {
    if (!keycloak || !authenticated.value) return token.value;
    try {
      await keycloak.updateToken(30);
      syncState();
      return token.value;
    } catch {
      authenticated.value = false;
      token.value = null;
      return null;
    }
  }

  async function login(redirectPath?: string) {
    if (!keycloak) return;
    await keycloak.login({ redirectUri: buildRedirectUri(redirectPath) });
  }

  async function loginWithGoogle(redirectPath?: string) {
    if (!keycloak) return;
    await keycloak.login({ idpHint: 'google', redirectUri: buildRedirectUri(redirectPath) });
  }

  async function register(redirectPath?: string) {
    if (!keycloak) return;
    await keycloak.register({ redirectUri: buildRedirectUri(redirectPath) });
  }

  async function logout() {
    if (!keycloak) return;
    await keycloak.logout({ redirectUri: `${window.location.origin}/welcome` });
  }

  return {
    ready,
    initializing,
    authenticated,
    token,
    profile,
    displayName,
    error,
    init,
    ensureFreshToken,
    login,
    loginWithGoogle,
    register,
    logout,
  };
});
