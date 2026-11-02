let accessToken: string | null = null;

// The refresh cookie is HttpOnly, so JS cannot see it. This flag only records "this browser signed in before",
// letting anonymous visitors skip a refresh call that is bound to 401.
const HINT_KEY = "fc.session";

function writeHint(on: boolean) {
  try {
    if (on) window.localStorage.setItem(HINT_KEY, "1");
    else window.localStorage.removeItem(HINT_KEY);
  } catch {
    // Storage blocked: fall back to always trying a refresh (see hasSessionHint).
  }
}

export function hasSessionHint(): boolean {
  try {
    return window.localStorage.getItem(HINT_KEY) === "1";
  } catch {
    return true;
  }
}

export function getAccessToken() {
  return accessToken;
}

export function setAccessToken(token: string | null) {
  accessToken = token;
  if (token) writeHint(true);
}

export function clearAccessToken() {
  accessToken = null;
  writeHint(false);
}
