from django.test import TestCase

class TestWorkspace(TestCase):

    def setUp(self):
        self.workspace1 = {
            "id": 1,
            "Address": "",
            "DailyRate": 100,
            "Deposit": 10,
            "IsAvailable": True
        }

        self.workspace2 = {
            "id": 2,
            "Address": "",
            "DailyRate": 100,
            "Deposit": 10,
            "IsAvailable": True
        }

        self.workspace3 = {
            "id": 3,
            "Address": "",
            "DailyRate": 100,
            "Deposit": 10,
            "IsAvailable": False
        }

        self.workspaces = [self.workspace1, self.workspace2, self.workspace3]


    def test_workspace_routing_correct(self):
        response = self.client.get("/api/workspace/")

        self.assertEqual(response.status_code, 200)

    def test_workspace_responsive(self):
        response = self.client.get("/api/workspace/1")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "application/json")

        data = response.json()["data"]
        self.assertEqual(type(data), dict)  #should return object
        self.assertEqual(data, self.workspace1)

    def test_workspace_all(self):
        response = self.client.get("/api/workspace/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "application/json")

        data = response.json()["data"]
        self.assertEqual(type(data), list) #should return list
        self.assertEqual(data.count, 3)