import { MotionConfig } from "framer-motion";
import {
  createContext,
  PropsWithChildren,
  useCallback,
  useContext,
  useEffect,
  useLayoutEffect,
  useMemo,
  useRef,
  useState,
} from "react";

import { useAuth } from "@/app/providers/AuthProvider";
import { GradientBackground } from "@/design/background/GradientBackground";
import {
  applyPrefs,
  computeCssState,
  DEFAULT_PREFS,
  loadLocalPrefs,
  Preferences,
  readEnv,
  sanitizePrefs,
  saveLocalPrefs,
} from "@/design/prefs";
import { usersApi } from "@/modules/users/api";

type PreferencesContextValue = {
  prefs: Preferences;
  update: (patch: Partial<Preferences>) => void;
  reset: () => void;
};

const PreferencesContext = createContext<PreferencesContextValue | undefined>(undefined);

const SAVE_DELAY_MS = 400;

export function PreferencesProvider({ children }: PropsWithChildren) {
  const { user } = useAuth();
  const [prefs, setPrefs] = useState<Preferences>(() => loadLocalPrefs());
  const [env, setEnv] = useState(readEnv);
  const prefsRef = useRef(prefs);
  const pendingRef = useRef<Partial<Preferences>>({});
  const timerRef = useRef<number>();
  const loggedIn = Boolean(user);

  // The OS can flip dark mode / reduced motion while the app is open.
  useEffect(() => {
    const queries = [
      "(prefers-color-scheme: dark)",
      "(prefers-reduced-transparency: reduce)",
      "(prefers-reduced-motion: reduce)",
    ].map((q) => window.matchMedia(q));
    const onChange = () => setEnv(readEnv());
    queries.forEach((mq) => mq.addEventListener("change", onChange));
    return () => queries.forEach((mq) => mq.removeEventListener("change", onChange));
  }, []);

  // Apply before paint so there is no flash when a preference changes.
  useLayoutEffect(() => {
    applyPrefs(prefs);
  }, [prefs, env]);

  // The database is the source of truth: adopt the account's preferences when a user signs in.
  useEffect(() => {
    if (!user) return;
    const next = sanitizePrefs(user.preferences);
    prefsRef.current = next;
    setPrefs(next);
    saveLocalPrefs(next);
    // Only when the account changes; later edits flow the other way (UI -> DB).
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [user?.id]);

  const flush = useCallback(() => {
    const patch = pendingRef.current;
    pendingRef.current = {};
    if (Object.keys(patch).length === 0) return;
    usersApi.updatePreferences(patch).catch(() => {
      // Keep the local copy; it will be re-sent with the next change.
      pendingRef.current = { ...patch, ...pendingRef.current };
    });
  }, []);

  const update = useCallback(
    (patch: Partial<Preferences>) => {
      const next = sanitizePrefs({ ...prefsRef.current, ...patch });
      prefsRef.current = next;
      applyPrefs(next); // straight to the DOM so sliders feel instant
      setPrefs(next);
      saveLocalPrefs(next);
      if (loggedIn) {
        pendingRef.current = { ...pendingRef.current, ...patch };
        window.clearTimeout(timerRef.current);
        timerRef.current = window.setTimeout(flush, SAVE_DELAY_MS);
      }
    },
    [flush, loggedIn],
  );

  const reset = useCallback(() => update(DEFAULT_PREFS), [update]);

  // Don't lose the last edit if the tab closes inside the debounce window.
  useEffect(() => {
    const onHide = () => {
      if (document.visibilityState === "hidden") flush();
    };
    document.addEventListener("visibilitychange", onHide);
    return () => document.removeEventListener("visibilitychange", onHide);
  }, [flush]);

  const css = useMemo(() => computeCssState(prefs, env), [prefs, env]);
  const value = useMemo(() => ({ prefs, update, reset }), [prefs, update, reset]);

  return (
    <PreferencesContext.Provider value={value}>
      <MotionConfig reducedMotion={css.reduceMotion ? "always" : "user"}>
        <GradientBackground animated={css.animatedBg} dark={css.dark} />
        {children}
      </MotionConfig>
    </PreferencesContext.Provider>
  );
}

export function usePreferences() {
  const context = useContext(PreferencesContext);
  if (!context) throw new Error("usePreferences must be used within PreferencesProvider");
  return context;
}
