index:  ; python -m ecr.ingest.build_index
mcp:    ; python -m ecr.mcp_server
api:    ; uvicorn ecr.api.main:app --reload --port 8000
test:   ; pytest -q
eval:   ; python eval/run_eval.py --url http://localhost/api
up:     ; docker compose up -d --build
web:    ; cd frontend && npm ci && npm run build && sudo mkdir -p /var/www/ecr && sudo rsync -a --delete dist/ /var/www/ecr/
rebuild-prod: ; docker compose run --rm api python -m ecr.ingest.build_index && docker compose restart mcp