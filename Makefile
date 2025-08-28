make requirements:
	pip install -r requirements

make venv:
	python -m venv venv && source venv/bin/activate && export PYTHONPATH=$(pwd)

#-------------------------

TF_DIR=terraform

init:
	terraform -chdir=$(TF_DIR) init

plan:
	terraform -chdir=$(TF_DIR) plan

apply:
	terraform -chdir=$(TF_DIR) apply -auto-approve

terraform:
	terraform -chdir=$(TF_DIR) init && terraform -chdir=$(TF_DIR) plan && terraform -chdir=$(TF_DIR) apply -auto-approve

#-------------------------

make build layer:
	mkdir -p dist
	mkdir -p python
	pip install -r terraform/requirements-lambda.txt -t python
	zip -r dist/dependencies.zip python
	rm -rf python

