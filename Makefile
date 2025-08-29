make requirements:
	pip install -r requirements

make venv:
	python -m venv venv 
	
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