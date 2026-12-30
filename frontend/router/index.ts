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
      path: "/home", name: "home",
      component: () => import("../child/Home.vue"),
      meta: { requiredRole: "child", requiresClassroomSession: true },
    },
    {
      path: "/activities", name: "activities",
      component: () => import("../activityPages/Activities.vue"),
      meta: { requiredRole: "child", requiresClassroomSession: true },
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
    // Member 4 routes. Teacher reports do not require an open classroom session.
    {
      path: "/dashboard",
      name: "member4-dashboard",
      component: () => import("../dashboardPages/views/TeacherDashboardView.vue"),
      meta: { requiredRole: "teacher" },
    },
    {
      path: "/dashboard/learner/:learnerId",
      name: "member4-report",
      component: () => import("../dashboardPages/views/LearnerReportView.vue"),
      meta: { requiredRole: "teacher" },
    },
    {
      path: "/progress/me",
      name: "member4-progress",
      component: () => import("../progressPages/views/ChildProgressView.vue"),
      meta: { requiredRole: "child", requiresClassroomSession: true },
    },
    {
      path: "/activities/counting",
      name: "counting-practice",
      component: () => import("../activityPages/CountingActivityView.vue"),
      meta: { requiredRole: "child", requiresClassroomSession: true },
    },
    {
      path: "/progress/demo",
      name: "member4-demo",
      component: () => import("../progressPages/views/ProgressDemoView.vue"),
      meta: { requiredRole: "child", requiresClassroomSession: true },
    },
    {
      path: "/:pathMatch(.*)*",
      redirect: "/login",
    },
  ],
});

router.beforeEach(async (to, from) => {
  if (!to.meta.requiresClassroomSession && !to.meta.requiredRole) {
    return true;
  }

  const store = useLoginStore();

  if (!store.isAuthenticated) {
    return {
      name: "teacher-login",
      query: { reason: "authentication_required" },
    };
  }

  // Leave the mounted activity intact when session verification is unavailable.
  // Never enter the requested route without checking its permissions.
  const keepActivity = from.meta.requiredRole === "child" && store.role === "child";
  if (keepActivity && !navigator.onLine) return false;
  try {
    const sessionValid = await store.verifySession();
    // verifySession() returns false for a valid teacher with no classroom
    // session; that teacher is still allowed to view their reports.
    if (to.meta.requiredRole && store.role !== to.meta.requiredRole) {
      return { name: "teacher-login", query: { reason: "not_authorized" } };
    }
    if (to.meta.requiresClassroomSession && !sessionValid) {
      return {
        name: "teacher-login",
        query: { reason: "classroom_session_required" },
      };
    }
    return true;
  } catch (error) {
    if (keepActivity && store.isAuthenticated && error instanceof Error &&
        "isAxiosError" in error && !("response" in error && error.response)) {
      window.dispatchEvent(new Event("ppdk:connection-error"));
      return false;
    }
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
