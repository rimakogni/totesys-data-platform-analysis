# Makefile (replace completely)

DIST := dist
DEPS := src/.deps

.PHONY: build clean tfinit tfplan tfapply

build: clean
	python -m pip install --upgrade pip
	python -m pip install -r requirements-lambda.txt -t $(DEPS)
	mkdir -p $(DIST)

	# ingest.zip
	cd $(DEPS) && zip -r ../../$(DIST)/ingest.zip .
	cd src && zip -ur ../$(DIST)/ingest.zip common ingest_lambda

	# transform.zip
	cd $(DEPS) && zip -r ../../$(DIST)/transform.zip .
	cd src && zip -ur ../$(DIST)/transform.zip common transform_lambda

clean:
	rm -rf $(DIST)
	rm -rf $(DEPS)/*
	find src -name "__pycache__" -type d -prune -exec rm -rf {} \;

tfinit:
	cd terraform && terraform init

tfplan:
	cd terraform && terraform plan

tfapply:
	cd terraform && terraform apply -auto-approve
