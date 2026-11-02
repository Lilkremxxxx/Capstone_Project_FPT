import "@fontsource-variable/inter";
import "@fontsource-variable/jetbrains-mono";
import React from "react";
import ReactDOM from "react-dom/client";

import { AuthProvider } from "@/app/providers/AuthProvider";
import { PreferencesProvider } from "@/app/providers/PreferencesProvider";
import { QueryProvider } from "@/app/providers/QueryProvider";
import { AppRouter } from "@/app/router";
import "@/app/styles.css";
import { applyPrefs, loadLocalPrefs } from "@/design/prefs";

// Before React renders: apply the last known preferences so the first paint already has the right theme.
applyPrefs(loadLocalPrefs());

ReactDOM.createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <QueryProvider>
      <AuthProvider>
        <PreferencesProvider>
          <AppRouter />
        </PreferencesProvider>
      </AuthProvider>
    </QueryProvider>
  </React.StrictMode>,
);
