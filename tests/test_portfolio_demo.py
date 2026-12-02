"""Executable walkthrough mirrored in the README. Run pytest with -s to view it."""

import secrets


def test_private_task_lifecycle(client):
    def register(username):
        email = f"{username}@EXAMPLE.ORG"
        password = secrets.token_urlsafe(24)
        response = client.post(
            "/auth/register",
            json={"username": username, "email": email, "password": password},
        )
        assert response.status_code == 201
        login = client.post("/auth/login", json={"identifier": email, "password": password})
        assert login.status_code == 200
        return {"Authorization": f"Bearer {login.json()['data']['access_token']}"}

    owner = register("editor")
    visitor = register("reviewer")
    response = client.post(
        "/tasks/",
        headers=owner,
        json={
            "title": "Review release notes",
            "priority": 4,
            "due_date": "2030-06-01T12:30:00+03:30",
        },
    )
    assert response.status_code == 201
    task = response.json()["data"]
    assert task["due_date"] == "2030-06-01T09:00:00Z"
    path = f"/tasks/{task['id']}"
    print(f"201  POST /tasks/             {task['title']} | due {task['due_date']}")

    response = client.get(path, headers=visitor)
    assert response.status_code == 404
    print(f"404  GET  {path}             Hidden from the second account")

    response = client.put(path, headers=owner, json={"is_completed": True})
    assert response.status_code == 200
    assert response.json()["data"]["is_completed"] is True
    print(f"200  PUT  {path}             Owner marked the task complete")

    response = client.get("/tasks/?completed=true&priority=4", headers=owner)
    assert response.status_code == 200
    assert [row["id"] for row in response.json()["data"]] == [task["id"]]
    print("200  GET  /tasks/             Completed, priority 4 | 1 match")
