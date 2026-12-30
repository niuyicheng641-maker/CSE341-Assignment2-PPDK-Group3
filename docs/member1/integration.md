# Integration contract • Member 1
Base branch member3-user-login at 0fdf996. Suggested feature branch member1-learning-activities-rewards. Do not overwrite team files with the entire ZIP. If merging a patch, first check out a clean branch based on that commit. Review shared changes to the router, avatar page, app shell, backend URL configuration and model registration. Resolve any migration numbering conflict with other branches before migrating.

## Member 2
Link the child homepage to the named Vue route activities (/activities). The temporary profile link is in AvatarSelectionView.vue. The login guard checks the active session. Dispatch window.dispatchEvent(new CustomEvent('ppdk:quiet',{detail:true})) while the view is mounted to silence it. Send false to unmute when appropriate. The page initially reads font_size, high_contrast, speech_enabled and speech_rate. Preserve the mounted view when showing a break overlay.

## Members 3 and 4
All calls require an active child Bearer token. Teacher and other-child access are denied. Learner identity is checked against the verified principal. All answers are zero-based choice indexes, one array of tries per step. Only the final choice may be correct. Example POST /api/activities/complete:

    {"learner_id":1,"attempt_id":"123e4567-e89b-42d3-a456-426614174000","activity_id":"02-count","answers":[[0,1],[2],[0]]}

GET /api/activities returns activities and saved stars. The answer keys support offline practice and are visible to the client. Scores are recalculated server-side from submitted histories. This is a learning aid, not a tamper-proof exam.

A completed activity earns one star, a second for at least half correct on the first try and a third for all first tries correct. A fresh replay uses a fresh UUID. Identical retries return created=false and the same award. Conflicting payloads are rejected. The server records completion at receipt time.

Listen for ppdk:activity-completed on window. event.detail carries attempt_id, learner_id, activity_id, category, status, score, total, steps_completed, completed_at, stars, balance and created. Upsert progress by attempt_id. GET /api/activities/history?offset=0 returns the current learner's results (without balance and created) and next_offset, null at the end. This is a proposed handoff to Progress Service. Teacher reports must use an authorized backend path, never a child token.

The loaded page works without network. Finished attempts queue in localStorage under ppdk.activity.pending.v1.<uuid> until acknowledged, without names, tokens or preferences. Keep the demo on a trusted device. The queue contains learner IDs and responses. If storage is unavailable, keep the tab open. Retry on reconnect, manual retry or reentry as the same learner. 401/403 returns to login. This does not provide offline cold start or in-progress recovery after closing the page. Coordinate with Member 4 before replacing the queue. Do not issue a second reward from Progress Service.

## Learning Garden update
GET /api/activities now includes completed, a list of distinct activity codes for the current learner. The seven original codes remain the Start level. Suffixes -l2 and -l3 represent Practise and Challenge. Keep the full ID in progress records. For badge display only, group the three levels by stripping these suffixes. The gallery derives one badge per completed group from acknowledged results, then awards Garden Champion when all seven groups are represented. No badge table or second star transaction is needed.

The teacher and avatar styling is isolated in frontend/App.vue and frontend/garden/teacher.css. The login views, password handling and account checks remain with Member 3. To retain the original shell, restore the original App.vue wrapper with a separate RouterView for the activities route. Keep the garden/base.css import for the learning page. Do not deploy the preview entry point or demo database.
