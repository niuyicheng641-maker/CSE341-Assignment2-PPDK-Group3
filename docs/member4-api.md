# Member 4 API and integration contract

Proposed integration contract based on actual Member 3 branch; not a claim about unseen Member 1 code. Same /api origin, existing Bearer JWT, standard JSON error envelope; no trailing slash. Status 200 for new and replayed accepted attempts (created discriminates), 400 invalid payload, 401 invalid/expired auth, 403 unauthorized, 409 completion UUID conflict. Retry 408/429/5xx and transport failures.

| Method | Path | Who | Function |
|---|---|---|---|
| POST | /api/progress | Child token, active authorized session, own learner | Save completed attempt (idempotent) |
| GET | /api/progress/me?limit=20&offset=0 | Child, own learner | Own progress and attempt history |
| GET | /api/dashboard | Teacher | Summaries for assigned learners, no classroom session required |
| GET | /api/dashboard/learner/{id}/report?limit=20&offset=0 | Teacher, assigned learner only | Report summary, category counts, paginated attempts, reward adapter |
| GET/PUT | /api/learner/{id}/preferences | Existing Member 3 auth rules | Reuse preference API |

Pagination limit 1–100, offset nonnegative. Overall metrics count all records, not just current page. Scores averaged across completed attempts, duration in seconds, average score null when no attempts. Category values: literacy, mathematics, cognitive, communication, daily_living, social. Map Member 1 categories before submission. AAC messages are not graded exercises.

### Completion POST

    {
      "completion_id": "43ba6a04-9f66-411b-9f72-e93343e09f8e",
      "learner_id": 1,
      "activity_id": "math-01",
      "category": "mathematics",
      "status": "completed",
      "score": 80,
      "duration_seconds": 120,
      "completed_at": "2026-12-27T01:00:00Z"
    }

Use unique UUID per attempt (NOT per sync), stable activity ID (string <=80 chars; integer IDs converted to string by client helper), integer score 0–100, duration 0–86400, ISO-8601 time. Same UUID + same payload after lost response returns HTTP 200, created:false. Changed payload or another learner reusing UUID yields 409 without overwriting. Server checks learner ownership using Member 3 helpers. Client does not decide authority or supply reward points.

Response contains created boolean and record with the submitted fields plus received_at. Timestamps may serialize with configured Malaysia timezone; equivalent instants compare equal.

### Member 1 / Member 2 frontend
At attempt start capture authorized scope and UUID:

    import { getProgressScope, newCompletionId, submitActivityCompletion } from "../progressPages";

    const scope = getProgressScope();
    const completionId = newCompletionId();
    if (!scope) throw new Error("Select an authorized learner first.");

    // After completing the activity, freeze actual score and elapsed active time.
    // Exclude breaks if Member 2 pauses the learning timer.
    const result = {
      completion_id: completionId,
      activity_id: "math-01", // Member 1's actual ID
      category: "mathematics" as const,
      score: 80, // replace with actual exercise score
      duration_seconds: 120,
      completed_at: new Date().toISOString(),
    };
    await submitActivityCompletion(result, scope); // durable local save then async sync

Do not POST separately: queue works both online and offline. If local saving fails retain result and retry with SAME UUID and timestamp. Member 2 may import SyncStatus from progressPages into already-loaded child home/activity layout. Bootstrap initializes automatic sync. Route guard requires online authorization when entering protected routes, so do not navigate to a new page offline; keep completion state in loaded activity until network returns. Child history /progress/me; teacher dashboard /dashboard.

### Member 1 backend reward connection
Member 1 owns reward calculation and persistence. Both new and replayed completions call an optional reward handler so retry can reconcile same attempt. In backend/config/settings.py set actual importable functions after Member 1 merges:

    MEMBER1_REWARD_COMPLETION_HANDLER = "services.rewardService.actual_module.actual_award_function"
    MEMBER1_REWARD_REPORT_PROVIDER = "services.rewardService.actual_module.actual_summary_function"

- Handler signature keyword args completion_id: str, learner_id: int, activity_id: str, category: str, score: int. Its service must perform actual catalogue validation and enforce unique completion_id in reward records so repeated calls allocate only once. Use same DB transaction, no irreversible external side effects. Member 4 wraps progress + configured handler atomically; failure rolls back and queue retries on 5xx.
- Provider called only after teacher ownership check: accepts learner_id: int, returns {"total_points":15,"achievements":["First activity"]}. Report reads provider; no invented values.
- Without provider report returns {"available":false,"total_points":null,"achievements":[]}. Demo ID member4-demo-math excluded from allocation. Remove/disable demo route/link when integrating real exercises.
- If activity catalogue uses real activity FK, coordinate migration and validate ID/category against catalogue. Current string ID avoids coupling to unknown schema. Keep repository access separated.

### Data model
Learner (Member 3) 1 to many Progress (Member 4). PK completion_id UUID; FK learner_id; fields activity_id, category, status, score, duration_seconds, completed_at, received_at. Unique key is server source of truth for replay deduplication; IndexedDB not an authorization boundary.
