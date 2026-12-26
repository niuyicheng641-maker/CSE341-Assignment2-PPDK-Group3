/**
 * Public composable API for other frontend members.
 *
 * Usage in a component setup():
 *   const { role, activeLearnerId, preferences } = useLoginSession();
 *
 * The two standalone functions are convenience getters for integration code:
 *   const learnerId = getActiveLearnerId();
 *   const role = getCurrentRole();
 *
 * Both require an active Pinia instance (call them from component setup or
 * a Pinia action). They read only the client mirror; the backend still
 * authorises every REST request.
 */
import { computed } from "vue";
import { storeToRefs } from "pinia";

import { useLoginStore } from "../stores/login";
import type { UserRole } from "../types";

export function useLoginSession() {
  const store = useLoginStore();
  const {
    role,
    teacher,
    classroomSession,
    activeLearner,
    preferences,
    isAuthenticated,
  } = storeToRefs(store);

  const activeLearnerId = computed<number | null>(
    () => store.activeLearner?.id ?? null,
  );

  return {
    store,
    isAuthenticated,
    role,
    teacher,
    classroomSession,
    activeLearner,
    activeLearnerId,
    preferences,
    /** Bound helper: current active learner id, or null outside a learner session. */
    getActiveLearnerId: (): number | null => store.activeLearner?.id ?? null,
    /** Bound helper: "teacher", "child", or null when signed out. */
    getCurrentRole: (): UserRole | null => store.role,
  };
}

/** Standalone getter for the currently selected learner id. */
export function getActiveLearnerId(): number | null {
  return useLoginStore().activeLearner?.id ?? null;
}

/** Standalone getter for the signed-in role. */
export function getCurrentRole(): UserRole | null {
  return useLoginStore().role;
}
