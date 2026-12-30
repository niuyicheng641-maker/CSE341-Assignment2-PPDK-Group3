"""Member 4 API integration tests using the real Member 3 authentication flow."""
import uuid
from datetime import timedelta
from django.utils import timezone
from rest_framework.test import APITestCase
from models.progress import Progress
from models.teacher import Teacher

class Member4Tests(APITestCase):
    fixtures = ["demo_data"]

    def login(self, username="teacher1", password="Teach@12345"):
        response = self.client.post("/api/auth/teacher-login", {"username":username,"password":password}, format="json")
        self.assertEqual(response.status_code, 200, response.content)
        return response.data["access"]

    def auth(self, token):
        return {"HTTP_AUTHORIZATION": f"Bearer {token}"}

    def child(self, teacher, learner=1, open_session=True):
        if open_session:
            resp = self.client.post("/api/auth/open-classroom-session", **self.auth(teacher))
            self.assertEqual(resp.status_code, 200, resp.content)
        resp = self.client.post("/api/auth/learner-session", {"learner_id":learner}, format="json", **self.auth(teacher))
        self.assertEqual(resp.status_code, 200, resp.content)
        return resp.data["access"]

    def payload(self, learner=1, **changes):
        return {"completion_id":str(uuid.uuid4()),"learner_id":learner,
                "activity_id":"math-01","category":"mathematics","status":"completed",
                "score":80,"duration_seconds":120,"completed_at":timezone.now().isoformat(),**changes}

    def send(self, token, payload):
        return self.client.post("/api/progress",payload,format="json",**self.auth(token))

    def test_valid_completion_and_own_progress(self):
        token=self.child(self.login())
        response=self.send(token,self.payload())
        self.assertEqual(response.status_code,200,response.content)
        self.assertTrue(response.data["created"])
        report=self.client.get("/api/progress/me",**self.auth(token))
        self.assertEqual(report.status_code,200,report.content)
        self.assertEqual(report.data["summary"]["completed"],1)
        self.assertEqual(report.data["summary"]["average_score"],80)
        self.assertEqual(report.data["records"][0]["learner_id"],1)

    def test_lost_ack_replay_does_not_duplicate(self):
        token=self.child(self.login())
        payload=self.payload()
        first=self.send(token,payload)
        retry=self.send(token,payload)
        self.assertEqual((first.status_code,retry.status_code),(200,200))
        self.assertTrue(first.data["created"])
        self.assertFalse(retry.data["created"])
        self.assertEqual(Progress.objects.count(),1)

    def test_changed_replay_rejected_and_original_retained(self):
        token=self.child(self.login())
        payload=self.payload()
        self.assertEqual(self.send(token,payload).status_code,200)
        changed=self.send(token,{**payload,"score":99})
        self.assertEqual(changed.status_code,409,changed.content)
        self.assertEqual(Progress.objects.get(pk=payload["completion_id"]).score,80)

    def test_child_cannot_write_another_learner(self):
        token=self.child(self.login(),1)
        response=self.send(token,self.payload(learner=2))
        self.assertEqual(response.status_code,403,response.content)
        self.assertEqual(Progress.objects.count(),0)

    def test_id_cannot_be_reused_under_another_learner(self):
        teacher=self.login()
        first=self.child(teacher,1)
        payload=self.payload()
        self.assertEqual(self.send(first,payload).status_code,200)
        second=self.child(teacher,2,open_session=False)
        result=self.send(second,{**payload,"learner_id":2})
        self.assertEqual(result.status_code,409,result.content)
        self.assertEqual(Progress.objects.count(),1)

    def test_validation_and_non_graded_aac_rejected(self):
        token=self.child(self.login())
        for bad in ({"score":101},{"score":-1},{"duration_seconds":-1},{"category":"AAC"},
                    {"status":"in_progress"},{"completion_id":"not-uuid"},
                    {"completed_at":(timezone.now()+timedelta(days=1)).isoformat()}):
            with self.subTest(bad=bad):
                result=self.send(token,self.payload(**bad))
                self.assertEqual(result.status_code,400,result.content)
        self.assertEqual(Progress.objects.count(),0)

    def test_auth_and_role_boundaries(self):
        teacher=self.login(); child=self.child(teacher)
        self.assertEqual(self.client.post("/api/progress",self.payload(),format="json").status_code,401)
        self.assertEqual(self.send(teacher,self.payload()).status_code,403)
        self.assertEqual(self.client.get("/api/progress/me",**self.auth(teacher)).status_code,403)
        self.assertEqual(self.client.get("/api/dashboard",**self.auth(child)).status_code,403)
        self.assertEqual(self.client.get("/api/dashboard/learner/1/report",**self.auth(child)).status_code,403)

    def test_teacher_dashboard_without_classroom_session_and_empty_metrics(self):
        teacher=self.login()
        result=self.client.get("/api/dashboard",**self.auth(teacher))
        self.assertEqual(result.status_code,200,result.content)
        self.assertEqual(result.data["summary"],{"learner_count":3,"completed":0,"average_score":None,"duration_seconds":0,"last_completed_at":None})
        self.assertEqual(len(result.data["categories"]),6)

    def test_teacher_dashboard_weighted_average_and_category_totals(self):
        teacher=self.login()
        child1=self.child(teacher,1)
        for score in [100,80]:
            self.assertEqual(self.send(child1,self.payload(score=score)).status_code,200)
        child2=self.child(teacher,2,open_session=False)
        self.assertEqual(self.send(child2,self.payload(learner=2,score=0,category="literacy")).status_code,200)
        response=self.client.get("/api/dashboard",**self.auth(teacher))
        self.assertEqual(response.status_code,200,response.content)
        self.assertEqual(response.data["summary"]["average_score"],60)
        self.assertEqual(response.data["summary"]["duration_seconds"],360)
        categories={c["category"]:c["completed"] for c in response.data["categories"]}
        self.assertEqual(categories["mathematics"],2)
        self.assertEqual(categories["literacy"],1)

    def test_report_scoped_and_paginated(self):
        teacher=self.login(); child=self.child(teacher)
        self.send(child,self.payload()); self.send(child,self.payload())
        report=self.client.get("/api/dashboard/learner/1/report?limit=1&offset=1",**self.auth(teacher))
        self.assertEqual(report.status_code,200,report.content)
        self.assertEqual(report.data["summary"]["completed"],2)
        self.assertEqual(len(report.data["records"]),1)
        self.assertEqual(report.data["offset"],1)
        self.assertEqual(report.data["rewards"], {"available": True, "total_points": 0, "achievements": []})
        with self.settings(MEMBER1_REWARD_REPORT_PROVIDER=None):
            standalone = self.client.get("/api/dashboard/learner/1/report", **self.auth(teacher))
            self.assertFalse(standalone.data["rewards"]["available"])
        self.assertEqual(self.client.get("/api/dashboard/learner/1/report?limit=0",**self.auth(teacher)).status_code,400)
        other=Teacher(username="other_teacher");other.set_password("Example@12345");other.save()
        other_token=self.login("other_teacher","Example@12345")
        self.assertEqual(self.client.get("/api/dashboard/learner/1/report",**self.auth(other_token)).status_code,403)
        data=self.client.get("/api/dashboard",**self.auth(other_token)).data
        self.assertEqual(data["summary"]["learner_count"],0)
        self.assertEqual(data["summary"]["completed"],0)

    def test_session_closed_then_reauthenticated_sync(self):
        teacher=self.login(); child=self.child(teacher)
        queued=self.payload()
        self.client.post("/api/auth/close-classroom-session",**self.auth(teacher))
        self.assertEqual(self.send(child,queued).status_code,401)
        new_token=self.child(teacher,1)
        self.assertEqual(self.send(new_token,queued).status_code,200)
        self.assertEqual(self.send(new_token,queued).data["created"],False)
        self.assertEqual(Progress.objects.count(),1)

    def test_reward_bridge_retries_same_completion_and_rolls_back_on_failure(self):
        from unittest.mock import Mock, patch
        from django.test import override_settings
        from services.loginService.exceptions import LoginServiceError
        teacher=self.login(); child=self.child(teacher)
        payload=self.payload()
        handler=Mock(side_effect=LoginServiceError("Reward service temporarily unavailable.", code="reward_unavailable", status_code=503))
        with override_settings(MEMBER1_REWARD_COMPLETION_HANDLER="member1.test_handler"):
            with patch("services.progressService.reward_bridge.import_string", return_value=handler):
                self.assertEqual(self.send(child,payload).status_code,503)
                self.assertEqual(Progress.objects.count(),0)
                handler.side_effect=None
                self.assertEqual(self.send(child,payload).status_code,200)
                self.assertEqual(self.send(child,payload).data["created"],False)
        self.assertEqual(Progress.objects.count(),1)
        self.assertEqual(handler.call_count,3)
        self.assertEqual({call.kwargs["completion_id"] for call in handler.call_args_list}, {payload["completion_id"]})

    def test_report_can_consume_member1_reward_reader(self):
        from unittest.mock import Mock, patch
        from django.test import override_settings
        teacher=self.login()
        reader=Mock(return_value={"total_points":7,"achievements":["Sample badge"]})
        with override_settings(MEMBER1_REWARD_REPORT_PROVIDER="member1.test_reader"):
            with patch("services.rewardService.reporting.import_string",return_value=reader):
                result=self.client.get("/api/dashboard/learner/1/report",**self.auth(teacher))
                self.assertEqual(result.status_code,200)
                self.assertEqual(result.data["rewards"],{"available":True,"total_points":7,"achievements":["Sample badge"]})
        reader.assert_called_once_with(1)
