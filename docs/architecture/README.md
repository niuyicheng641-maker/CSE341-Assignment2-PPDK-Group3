# How a lesson reaches both reports

[Project overview](../../README.md) · [Screenshots](../screenshots/README.md) · [Test evidence](../testing/README.md) · [Hosting guide](../deployment.md)

A shared tablet changes hands during a lesson. The server must keep the teacher’s reports private, let the child finish a loaded exercise after a connection loss and recognise a result that arrives twice.

## Components

![The Vue classroom calls Django services over a same-origin API. Django checks access and saves attempts, progress and rewards together.](classroom.svg)

| Assignment 1 perspective | Implementation in the prototype | Owner in Assignment 1 |
| --- | --- | --- |
| Logical view | [Classroom access](../../backend/services/loginService), [activities](../../backend/services/activityService), [rewards](../../backend/services/rewardService) and [reports](../../backend/services/dashboardService) have separate responsibilities. | Sang Jianing |
| Process and use-case views | A teacher opens the session. A learner completes an activity. The server saves a result and the teacher reviews it. The retry path below covers network loss. | DIWEICHEN |
| Development view | [Vue routes](../../frontend/router/index.ts) use [Django endpoints](../../backend/routes_controller). Services apply rules before calling the [repositories](../../backend/repository). | Niu Yicheng |
| Physical view and quality scenarios | A tablet or smartboard runs the browser. The [local launcher](../../scripts/run_classroom.py) serves the built interface and API together. The [hosted configuration](../../backend/config/cloud.py) connects Django to PostgreSQL. | Rakesh Reddy Bakkireddy |

## The path of one attempt

1. **Authorise the device.** The teacher opens a classroom. Selecting a picture starts a restricted learner session. [Authorisation checks](../../backend/services/loginService/authorization.py) also run on the server.
2. **Start a lesson.** [Activities.vue](../../frontend/activityPages/Activities.vue) loads a catalogue from Django. An attempt receives a unique ID when the exercise begins. The [activity clock](../../frontend/child/useActivityClock.ts) excludes time spent in Break.
3. **Finish offline.** The [Garden client](../../frontend/activityPages/client.ts) keeps the unsent ID and answer history in local storage. The result says **Stars pending**. Reconnection retries the same submission.
4. **Grade and save.** The [activity service](../../backend/services/activityService/activities.py) validates the answer history. For each question, the first selection determines the score. Two correct first selections out of three round to 67%. The [reward rules](../../backend/services/rewardService/rules.py) award two stars.
5. **Keep the result consistent.** The [repository](../../backend/repository/learning.py) links the new progress row to the attempt ID. One transaction covers the attempt, award and progress row. An identical replay cannot earn another award. A conflicting submission fails.
6. **Read both views.** [My progress](../../frontend/progressPages/views/ChildProgressView.vue) and the [teacher report](../../frontend/dashboardPages/views/LearnerReportView.vue) use a [shared reward summary](../../backend/services/rewardService/reporting.py) and [badge catalogue](../../database/garden_badges.json). An activity unlocks one badge across all three levels.

## Offline boundaries

| Path | What is stored | Recovery |
| --- | --- | --- |
| Count together and the other Garden activities | The browser queues the attempt in local storage. | The activity service grades it when connectivity returns. |
| Count the dots | A separate [IndexedDB queue](../../frontend/progressPages/offline/storage.ts) stores a practice result scoped to the teacher and learner. | The [sync module](../../frontend/progressPages/offline/sync.ts) retries the completion. Practice earns no Garden stars. |
| Static interface files | The [service worker](../../frontend/public/member4-sw.js) caches eligible built assets. | Previously loaded files can be read locally. The worker excludes API data and credentials. |

The learner needs an active session and a loaded exercise. Sign-in and fresh session checks require a connection. Keep the activity tab open until it syncs. Clearing site data can remove pending results.

## Running the design

The local prototype stores a fictional classroom in SQLite. The [hosted classroom](https://ppdk-learning-garden-g3.vercel.app/login) uses a Vue build, one [Django WSGI entry point](../../api/index.py) and an external PostgreSQL database. The [schema merge](../../database/schema/0003_merge.py) reconciles the activity and progress migrations. The hosted runtime uses a restricted database role. A separate role applies schema changes. See [deployment and verification](../deployment.md).
