# make up | run | test | bench | fail | down        (all MPI work happens inside the `mpi` container)
EXEC = docker compose exec -T mpi

up:
	docker compose up -d --build

run:
	$(EXEC) bash run.sh run

test:
	$(EXEC) bash run.sh test

bench:
	$(EXEC) bash run.sh bench

fail:      # live REST system: stop a storage node and watch it being re-replicated
	docker compose stop storage-node-1
	@echo "open http://localhost:5000/dashboard - the node goes offline after 10 s, chunks are re-replicated"

down:
	docker compose down

.PHONY: up run test bench fail down
