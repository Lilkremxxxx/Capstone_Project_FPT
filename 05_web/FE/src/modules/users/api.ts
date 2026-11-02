import type { Preferences } from "@/design/prefs";
import { apiRequest } from "@/shared/api/http";

export const usersApi = {
  updatePreferences(patch: Partial<Preferences>) {
    return apiRequest<Preferences>("/users/me/preferences", {
      method: "PATCH",
      body: JSON.stringify(patch),
    });
  },
};
