import { browserSupportsWebAuthn, startAuthentication, startRegistration } from "@simplewebauthn/browser";
import type { PublicKeyCredentialCreationOptionsJSON, PublicKeyCredentialRequestOptionsJSON } from "@simplewebauthn/browser";

import { apiRequest } from "@/shared/api/http";
import type { ReauthProof } from "@/modules/auth/api";
import type { AuthResponse } from "@/shared/types/api";

export type Passkey = { id: string; name: string; created_at: string; last_used_at: string | null };
type Options<T> = { state: string; options: T };

const post = <T>(path: string, body?: unknown) =>
  apiRequest<T>(`/auth/passkeys${path}`, { method: "POST", body: body === undefined ? undefined : JSON.stringify(body) });

export const passkeysApi = {
  supported: browserSupportsWebAuthn,
  list() {
    return apiRequest<Passkey[]>("/auth/passkeys");
  },
  remove(id: string, proof?: ReauthProof) {
    return apiRequest<void>(`/auth/passkeys/${id}`, { method: "DELETE", body: proof ? JSON.stringify(proof) : undefined });
  },
  /** Re-auth is checked here, before the device PIN / fingerprint prompt, so a refused request leaves no passkey behind. */
  async prepare(proof?: ReauthProof) {
    const begun = await post<Options<PublicKeyCredentialCreationOptionsJSON>>("/register/options", proof);
    return { state: begun.state, credential: await startRegistration({ optionsJSON: begun.options }) };
  },
  /** The server stores the new public key. The ceremony state is single-use: it is spent as soon as the server reads it. */
  register(prepared: { state: string; credential: unknown }, name: string, second: { code?: string; recovery_code?: string }) {
    return post<Passkey>("/register", { ...prepared, name, ...second });
  },
  /** Re-confirm a destructive action: one of this account's passkeys, PIN / biometric required. */
  async reauth() {
    const begun = await post<Options<PublicKeyCredentialRequestOptionsJSON>>("/reauth/options");
    return { state: begun.state, credential: await startAuthentication({ optionsJSON: begun.options }) };
  },
  /** Second sign-in step after a password or Google: answer with one of that account's passkeys. */
  async mfa(mfaToken: string) {
    const begun = await post<Options<PublicKeyCredentialRequestOptionsJSON>>("/mfa/options", { mfa_token: mfaToken });
    return { state: begun.state, credential: await startAuthentication({ optionsJSON: begun.options }) };
  },
  /** No email needed: the device offers the passkeys it holds for this site. */
  async signIn() {
    const begun = await post<Options<PublicKeyCredentialRequestOptionsJSON>>("/login/options");
    const credential = await startAuthentication({ optionsJSON: begun.options });
    return post<AuthResponse>("/login", { state: begun.state, credential });
  },
};

/** The user closed the system prompt or it timed out: not an error worth a red banner. */
export const isCancelled = (err: unknown) => err instanceof Error && (err.name === "NotAllowedError" || err.name === "AbortError");
