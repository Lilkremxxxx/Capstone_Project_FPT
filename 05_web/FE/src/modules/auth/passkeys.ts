import { browserSupportsWebAuthn, startAuthentication, startRegistration } from "@simplewebauthn/browser";
import type { PublicKeyCredentialCreationOptionsJSON, PublicKeyCredentialRequestOptionsJSON } from "@simplewebauthn/browser";

import { apiRequest } from "@/shared/api/http";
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
  remove(id: string) {
    return apiRequest<void>(`/auth/passkeys/${id}`, { method: "DELETE" });
  },
  /** The browser asks for the device PIN / fingerprint, then the server stores the new public key. */
  async enrol(name: string, second: { code?: string; recovery_code?: string }) {
    const begun = await post<Options<PublicKeyCredentialCreationOptionsJSON>>("/register/options");
    const credential = await startRegistration({ optionsJSON: begun.options });
    return post<Passkey>("/register", { state: begun.state, credential, name, ...second });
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
