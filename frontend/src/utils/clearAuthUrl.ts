const AUTH_PARAMS = new Set([
  'code',
  'state',
  'session_state',
  'iss',
  'error',
  'error_description',
  'error_uri',
]);

function stripAuthParams(params: URLSearchParams) {
  let changed = false;
  for (const key of AUTH_PARAMS) {
    if (params.has(key)) {
      params.delete(key);
      changed = true;
    }
  }
  return changed;
}

export function clearAuthArtifactsFromUrl() {
  let changed = false;

  if (window.location.search) {
    const searchParams = new URLSearchParams(window.location.search);
    if (stripAuthParams(searchParams)) {
      window.history.replaceState(
        null,
        document.title,
        `${window.location.pathname}${searchParams.toString() ? `?${searchParams}` : ''}${window.location.hash}`,
      );
      changed = true;
    }
  }

  if (window.location.hash?.startsWith('#')) {
    const fragment = window.location.hash.slice(1);
    const hashParams = new URLSearchParams(fragment);
    if (stripAuthParams(hashParams)) {
      const newHash = hashParams.toString() ? `#${hashParams}` : '';
      const url = `${window.location.pathname}${window.location.search}${newHash}`;
      window.history.replaceState(null, document.title, url);
      changed = true;
    }
  }

  return changed;
}
