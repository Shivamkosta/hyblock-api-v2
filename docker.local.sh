docker build -t professional-api-v2:latest .
docker run --env-file .env -it -p 5000:5000 -e PY_ENV=local -v $(pwd):/app professional-api-v2:latest
uvicorn src.app.main:app --reload --port 5000

pre-commit clean # removing from .git/pre-commit means
pre-commit install  # Ensure pre-commit is installed
pre-commit run --all-files  # Run  manually once to test
pytest src/test/ -v -p no:warnings
pytest test/test_global_net_long_short.py -s -v --log-cli-level=ERROR -p no:warnings


