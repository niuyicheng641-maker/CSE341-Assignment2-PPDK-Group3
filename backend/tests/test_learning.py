import uuid
from rest_framework.test import APITestCase
from models.learning import Activity, Attempt, Reward


class LearningTests(APITestCase):
    fixtures = ["demo_data", "activities"]

    def setUp(self):
        def post(route, data):
            return self.client.post('/api/auth/'+route, data, format='json').data
        def token(data):
            self.client.credentials(HTTP_AUTHORIZATION="Bearer "+data["access"])
        auth = post('teacher-login', dict(username='teacher1', password='Teach@12345'))
        token(auth)
        post('open-classroom-session', {})
        self.teacher = auth
        token(post('learner-session', dict(learner_id=1)))
        self.data = dict(attempt_id=str(uuid.uuid4()), activity_id='02-count',
                         learner_id=1, answers=[[1],[2],[0]])

    def send(self, **changes):
        return self.client.post('/api/activities/complete', self.data | changes, format='json')

    def test_catalog(self):
        rows = self.client.get('/api/activities').data['activities']
        self.assertEqual(len(set(a['category'] for a in rows)), 6)
        for row in rows:
            r = self.send(activity_id=row['code'], attempt_id=str(uuid.uuid4()),
                          answers=[[s['correct']] for s in row['steps']])
            self.assertEqual(r.data['stars'], 3)
        self.assertEqual(self.client.get('/api/activities').data['stars'], 3*len(rows))
        badges = self.client.get("/api/progress/me").data["rewards"]["achievements"]
        self.assertEqual(len(badges), 8)
        self.assertEqual(badges[-1], "Garden Champion")

    def test_extension(self):
        a = Activity.objects.get(pk='02-count')
        a.pk = 'new-count'
        a.save(force_insert=True)
        self.assertEqual(self.send(activity_id=a.pk).data['stars'],3)
        self.assertEqual(self.send(attempt_id=str(uuid.uuid4())).data['balance'],6)

    def test_first_letters_can_be_added_to_six_existing_activities_as_data(self):
        # Use the same fixture rows and API as the classroom, inside this test database.
        added = list(Activity.objects.filter(title="First letters").order_by("code"))
        self.assertEqual(len(added), 3)
        Activity.objects.filter(pk__in=[item.pk for item in added]).delete()

        def catalogue():
            response = self.client.get("/api/activities")
            self.assertEqual(response.status_code, 200)
            return {row["code"]: row for row in response.data["activities"]}

        original = catalogue()
        self.assertEqual(len(original), 18)
        self.assertEqual(len({row["title"] for row in original.values()}), 6)
        Activity.objects.bulk_create(added)
        extended = catalogue()
        self.assertEqual(len(extended), 21)
        self.assertEqual(len({row["title"] for row in extended.values()}), 7)
        self.assertEqual({code: extended[code] for code in original}, original)
        for exercise in added:
            row = extended[exercise.pk]
            result = self.send(
                activity_id=exercise.pk, attempt_id=str(uuid.uuid4()),
                answers=[[step["correct"]] for step in row["steps"]],
            )
            self.assertEqual(result.status_code, 200)
            self.assertEqual(result.data["stars"], 3)
        self.assertEqual(self.send().data["stars"], 3)

    def test_retry(self):
        self.assertTrue(self.send().data['created'])
        self.assertFalse(self.send().data['created'])
        self.assertEqual(self.send(answers=[[0,1],[2],[0]]).status_code,400)
        self.assertEqual(Reward.objects.count(),1)

    def test_progress_bridge(self):
        answers = [[0, 1], [2], [0]]
        for _ in range(2):
            self.assertEqual(self.send(answers=answers, duration_seconds=17).status_code, 200)
        report = self.client.get("/api/progress/me").data
        self.assertEqual(report["summary"]["completed"], 1)
        row = report["records"][0]
        self.assertEqual(str(row["completion_id"]), self.data["attempt_id"])
        self.assertEqual(row["category"], "mathematics")
        self.assertEqual(row["score"], 67)
        self.assertEqual(row["duration_seconds"], 17)
        self.client.credentials(HTTP_AUTHORIZATION="Bearer "+self.teacher["access"])
        report = self.client.get("/api/dashboard/learner/1/report").data
        self.assertEqual(report["summary"]["completed"], 1)

    def test_scoring(self):
        self.assertEqual(self.send(answers=[[0,1],[2],[0]], stars=99).data['stars'],2)
        self.assertEqual(self.send(attempt_id=str(uuid.uuid4()),answers=[[0,1],[1,2],[1,0]]).data['stars'],1)

    def test_validation(self):
        for answers in ([], [[1]], [[1],[2],[2]], [[-1,1],[2],[0]], [[True],[2],[0]]):
            self.assertEqual(self.send(answers=answers).status_code,400)
        self.assertEqual(self.send(activity_id='missing').status_code,404)
        self.assertFalse(Attempt.objects.exists())

    def test_scope(self):
        self.assertEqual(self.send(learner_id=2).status_code,403)
        self.client.credentials(HTTP_AUTHORIZATION='Bearer '+self.teacher['access'])
        self.assertEqual(self.send().status_code,403)
        self.client.credentials()
        self.assertEqual(self.send().status_code,401)

    def test_history(self):
        self.send()
        self.send()
        url = '/api/activities/history'
        page = self.client.get(url).data
        self.assertEqual(len(page['results']), 1)
        self.assertEqual(page['results'][0]['stars'], 3)
        self.assertEqual(page['results'][0]['attempt_id'],self.data['attempt_id'])
        self.assertEqual(self.client.get(url+'?offset=1').data['results'], [])
        self.assertEqual(self.client.get(url+'?offset=-1').status_code,400)
        self.client.credentials(HTTP_AUTHORIZATION='Bearer '+self.teacher['access'])
        self.assertEqual(self.client.get(url).status_code, 403)
        token=self.client.post('/api/auth/learner-session',{'learner_id':2},format='json').data['access']
        self.client.credentials(HTTP_AUTHORIZATION='Bearer '+token)
        self.assertEqual(self.client.get(url).data['results'], [])

    def test_badge_progress_by_learner(self):
        self.assertEqual(self.client.get('/api/activities').data['completed'], [])
        self.send()
        self.send(attempt_id=str(uuid.uuid4()))
        self.assertEqual(self.client.get('/api/activities').data['completed'], ['02-count'])
        self.client.credentials(HTTP_AUTHORIZATION='Bearer '+self.teacher['access'])
        token = self.client.post('/api/auth/learner-session', {'learner_id':2}, format='json').data['access']
        self.client.credentials(HTTP_AUTHORIZATION='Bearer '+token)
        self.assertEqual(self.client.get('/api/activities').data['completed'], [])

    def test_levels(self):
        codes = set(Activity.objects.values_list('pk',flat=True))
        base = [key for key in codes if not key.endswith(('-l2','-l3'))]
        self.assertGreaterEqual(len(base), 7)
        for key in ["01-words", "02-count", "03-shapes", "04-talk", "05-wash", "06-friends", "07-first"]:
            self.assertIn(key+'-l2',codes)
            self.assertIn(key+'-l3',codes)


    def test_awards_in_both_reports_are_scoped_and_replay_safe(self):
        for _ in range(2):
            self.assertEqual(self.send(answers=[[0, 1], [2], [0]], duration_seconds=17).status_code, 200)
        own = self.client.get("/api/progress/me").data
        self.assertEqual(own["rewards"], {"available": True, "total_points": 2, "achievements": ["Number Star"]})
        self.assertEqual(own["records"][0]["stars"], 2)
        self.assertEqual(own["records"][0]["activity_title"], "Count together")
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + self.teacher["access"])
        teacher = self.client.get("/api/dashboard/learner/1/report").data
        self.assertEqual(own["rewards"], teacher["rewards"])
        self.assertEqual(own["records"], teacher["records"])
        other = self.client.get("/api/dashboard/learner/2/report").data
        self.assertEqual(other["rewards"], {"available": True, "total_points": 0, "achievements": []})

    def test_different_levels_earn_stars_once_per_attempt_and_one_badge_per_family(self):
        for code in ["02-count", "02-count-l2", "02-count-l3"]:
            activity = Activity.objects.get(pk=code)
            response = self.send(attempt_id=str(uuid.uuid4()), activity_id=code,
                                 answers=[[step["correct"]] for step in activity.steps])
            self.assertEqual(response.status_code, 200)
        awards = self.client.get("/api/progress/me").data["rewards"]
        self.assertEqual(awards["total_points"], 9)
        self.assertEqual(awards["achievements"], ["Number Star"])

    def test_garden_requires_a_graded_answer_and_safe_completion_id(self):
        from django.utils import timezone
        data = dict(completion_id=self.data["attempt_id"], activity_id="02-count", learner_id=1,
                    category="mathematics", score=100, duration_seconds=10,
                    completed_at=timezone.now().isoformat())
        self.assertEqual(self.client.post("/api/progress", data, format="json").status_code, 400)
        data["activity_id"] = "member4-practice-counting"
        self.assertIn(self.client.post("/api/progress", data, format="json").status_code, [200, 201])
        self.assertEqual(self.send().status_code, 400)
        self.assertFalse(Attempt.objects.exists())
        self.assertFalse(Reward.objects.exists())
        self.assertEqual(self.client.get("/api/progress/me").data["rewards"]["total_points"], 0)
