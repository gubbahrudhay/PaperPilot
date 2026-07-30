.PHONY: start stop logs restart build clean

start:
	docker compose up -d

stop:
	docker compose down

logs:
	docker compose logs -f

restart:
	docker compose restart

build:
	docker compose build

clean:
	docker compose down -v
	rm -rf ./ResearchLens
