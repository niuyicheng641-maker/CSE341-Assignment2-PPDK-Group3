/**
 * Vue Router for the User Login Module.
 *
 * Package dependencies point downward: router -> loginPages. The login pages
 * never import this router, which keeps the Development View acyclic.
 *
 * The guard is a UX convenience only. The Django backend must reject every
 * unauthorised request even if this guard is bypassed.
 */
import { createRouter, createWebHistory } from "vue-router";

import { useLoginStore } from "../loginPages/stores/login";

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: "/activities",
      name: "activities",
      component: () => import("../activityPages/Activities.vue"),
      meta: { requiresClassroomSession: true },
    },
    {
      path: "/",
      redirect: "/login",
    },
    {
      // Always public so a teacher can sign in again after child mode or after
      // a classroom session has been closed.
      path: "/login",
      name: "teacher-login",
      component: () => import("../loginPages/views/TeacherLoginView.vue"),
    },
    {
      path: "/avatars",
      name: "avatar-selection",
      component: () => import("../loginPages/views/AvatarSelectionView.vue"),
      meta: { requiresClassroomSession: true },
    },
    {
      path: "/:pathMatch(.*)*",
      redirect: "/login",
    },
  ],
});

router.beforeEach(async (to) => {
  if (!to.meta.requiresClassroomSession) {
    return true;
  }

  const store = useLoginStore();

  if (!store.isAuthenticated) {
    return {
      name: "teacher-login",
      query: { reason: "authentication_required" },
    };
  }

  try {
    const sessionValid = await store.verifySession();
    if (sessionValid && to.name === "activities" && store.role !== "child")
      return { name: "avatar-selection" };
    if (!sessionValid) {
      return {
        name: "teacher-login",
        query: { reason: "classroom_session_required" },
      };
    }
    return true;
  } catch {
    // 401/403 is cleared and redirected by the axios interceptor. For any
    // other failure, fail closed and let the teacher sign in again.
    store.clearSession();
    return {
      name: "teacher-login",
      query: { reason: "session_unavailable" },
    };
  }
});

export default router;
