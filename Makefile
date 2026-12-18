# up / run / bench / test / down
.PHONY: up run bench test down
up:      ## start the Docker cluster
	docker compose up -d --build
run:     ## upload + download a sample file through the Docker cluster and verify it
	docker compose exec web sh -c "python src/distributed/client.py upload data/sample/sample_2_5MB.bin && cd /tmp && python /app/src/distributed/client.py download sample_2_5MB.bin && cmp sample_2_5MB.bin /app/data/sample/sample_2_5MB.bin && echo 'OK: downloaded file is identical to the original'"
bench:   ## 1,2,4,6 workers x 3 runs inside Docker -> results.csv + docs/speedup.png
	docker compose --profile bench run --rm bench
test:    ## correctness (serial == distributed) then the full system test
	python tests/test_correctness.py
	python tests/test_system.py
down:
	docker compose down
