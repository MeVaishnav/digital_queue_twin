.PHONY: up down build train simulate init_db
up:
	docker-compose up --build -d

down:
	docker-compose down -v

build:
	docker-compose build

train:
	docker-compose run --rm backend python /app/ml/train_baseline.py

simulate:
	# run simulator locally (needs python) or use docker run:
	python simulator/simulate.py --target http://localhost:8000/ingest/buckets --locations 1 --interval 10

init_db:
	docker exec -i dq_db psql -U $$(grep POSTGRES_USER .env | cut -d '=' -f 2) -d $$(grep POSTGRES_DB .env | cut -d '=' -f 2) -f /docker-entrypoint-initdb.d/init_db.sql
