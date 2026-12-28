# FastAPI-MySql-k8s

Todo CRUD API with FastAPI and MySQL.

Needs Python 3.10+ and Docker.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt

docker run -d --name todo-mysql -p 3306:3306 -e MYSQL_ROOT_PASSWORD=root -e MYSQL_DATABASE=tododb mysql:8.4
# wait about 30 seconds for MySQL to start
fastapi dev main.py
```

Swagger UI: http://127.0.0.1:8000/docs

The root/root password is for local practice only.
