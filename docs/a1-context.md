# PPDK Digital Learning Platform — Architecture Context (Assignment 1)

## 1. Project and Stack

Project: PPDK Digital Learning Platform, a web-based learning platform for children with special needs (including autistic learners) at PPDK USM, used on shared tablets and classroom smartboards. Teachers sign in to manage learners; children select a recognizable avatar to enter their own profile.

Stack (fixed): Vue 3 + TypeScript frontend; Python Django REST Framework backend; SQLite database; REST API between modules.

Roles: Member 1 Learning Activity; Member 2 Learner UI and integration; Member 3 Authentication and Student Management (Security); Member 4 Progress, Reports and Reliability. I am Member 3.

## 2. Logical View: My Module (Table 2.1, verbatim)

User Login Module: "Manages teacher sign-in and child avatar-based profile entry. Selecting an avatar opens the child's learner profile and loads its saved preferences; teacher-only functions remain access-controlled."

Related flows:

- User Login -> Learning Activity: supplies the selected child profile and its saved interaction preferences.
- Teacher Dashboard -> Learner Profile / Learning Activity: stores per-child interaction preferences.
- AAC communication requests are not treated as graded exercise results.
- Accessibility features are integrated into existing modules, not separate top-level modules.

## 3. Process View: Login Path (Figure 3.1, first two phases)

1. Teacher -> Teacher UI: Sign In
2. Teacher UI -> API Controller: Submit credentials
3. API Controller -> Auth Service: Authenticate teacher
4. Auth Service -> Repository: Verify teacher account
5. Repository -> Database: Query teacher record
6. return: Account status -> Authentication result -> Login success
7. Teacher -> Teacher UI: Open learner session
8. Child -> Learner UI: Select learner avatar
9. Learner UI -> API Controller: Request learner profile
10. API Controller -> Auth Service: Load learner profile and preferences
11. Auth Service -> Repository: Retrieve learner data
12. Repository -> Database: Query learner profile and preferences
13. return: Learner session data -> Display learner home

Hard constraints:

- Every request goes API Controller -> Service -> Repository -> Database. The frontend never talks to the database.
- routes-controller validates but holds no business rule; a service holds no data access; repository holds no decision logic.
- Avatar entry happens only after a teacher has signed in and opened the classroom session.

## 4. Use Case View 4.1: User Login and Profile Access

Actors: Teacher, Child.

Use cases: Teacher Login; Open Authorized Classroom Session; Select Learner Profile; Enter Learning Session; Access Teacher Dashboard (authorization required, teacher role only).

## 5. Development View: Package Structure

Table 5.1:

- frontend = interface level (loginPages, activityPages, progressPages, rewardPages, dashboardPages, widgets, router); may use backend routes-controller only, never the database.
- backend = problem domain (loginService, activityService, progressService, rewardService, dashboardService behind routes-controller, plus repository and models); may use the database, never the frontend.
- database = entities as tables and indexes (user, learner, activity, progress, reward, preference); uses nothing.

Listing 5.1 frontend:

```
frontend
 |-- loginPages     User Login screens (teacher sign-in, avatar entry)
 |-- activityPages  Learning Activity screens (exercises, AAC board)
 |-- progressPages  Progress Tracking screens (activity results)
 |-- rewardPages    Reward screens (points, achievements)
 |-- dashboardPages Teacher Dashboard screens (reports, preferences)
 |-- widgets        shared accessible UI elements
 `-- router         role-based navigation
```

Listing 5.2 backend:

```
backend
 |-- routes-controller  public interface; request parsing, validation
 |-- services           one module per Logical View function
 |-- repository         access to the data entities
 `-- models (entity)    data entities
```

Listing 5.3 database:

```
database
 |-- schema  user, learner, activity, progress, reward, preference
 `-- seed    reference and demonstration data
```

Rules: depends-on arrows point downward only, four use arrows, none upwards, no loops; one page package and one service module per Logical View module; widgets holds what every page reuses; modules are assigned among team members for parallel work.

Mapping to our stack: loginPages -> Vue views for teacher sign-in and avatar entry; router -> Vue Router with teacher and child guards; loginService -> Django app for authentication, learner profiles and saved preferences; middleware -> backend authorization checks (Django permission classes or decorators); repository -> a real module separating ORM queries from views; models -> User, Learner, LearnerPreference, Role; database/schema -> migrations; database/seed -> Django fixtures with demo teacher accounts and learner profiles.

## 6. Physical View

Application server hosts the web application and backend API (authentication, activity, progress, reward, reporting). Database server stores learner profiles and preferences, activities, results, progress and rewards; access is through the backend Repository. Devices connect over Wi-Fi using HTTPS; learner and teacher interfaces never connect to the database directly. A teacher signs in and opens an authorized classroom session; the child selects a familiar avatar to access their learner profile and saved interaction preferences.

## 7. Quality Attribute: Security (Table 7.2, verbatim)

Scenario: "A child or unauthorized teacher must not access another learner's reports or settings."

Mechanism: "Teacher authentication, authorized classroom sessions, learner-specific profiles and backend authorization checks. Avatar selection identifies the learner within a teacher-authorized session; it is not a standalone security credential."

Evidence: "Test that authorized teachers can access assigned learners' reports and preferences, while unauthorized users cannot; confirm the frontend never connects directly to the database."

Risk (Section 7.3): shared tablets; the current learner profile must be selected correctly; the application must prevent learners from accessing other children's records; teacher-only reports and preference settings require authorization; cached personal data should be minimized.

Reference for comments: OWASP Authorization Cheat Sheet.

## 8. My Deliverables and Boundary

Deliverables:

1. Teacher authentication with hashed passwords; session or JWT issued on success.
2. Authorized classroom session created after successful teacher login; avatar entry rejected outside it.
3. Learner avatar entry resolving profile and saved preferences inside the classroom session.
4. Backend authorization checks on every protected endpoint (teacher-only vs child-only).
5. Learner profile management APIs (list, create, update) and learner preference read and update APIs.
6. Session lifecycle: logout invalidates the session; expired or forged tokens rejected.
7. Frontend login form, token storage, request interceptor, router guards, role-based visibility.
8. Security test cases with steps and expected results, usable as report evidence.

Out of scope: activity content and evaluation, AAC board, reward logic, progress records, teacher report pages, offline sync, accessibility styling. Do not create or modify files in other members' areas; expose REST APIs for them to call instead.

## 9. Status Codes and Response Convention

401 for unauthenticated requests, 403 for authenticated but unauthorized requests, 400 for invalid input, 200 for success. All responses return JSON.
