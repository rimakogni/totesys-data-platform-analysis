TF_DIR=terraform
DIST_DIR=dist

# Install dev requirements
requirements:
	pip install -r requirements.txt

# Create virtualenv
venv:
	python -m venv venv

# Terraform commands
init:
	terraform -chdir=$(TF_DIR) init

plan:
	terraform -chdir=$(TF_DIR) plan

apply:
	terraform -chdir=$(TF_DIR) apply -auto-approve

terraform:
	terraform -chdir=$(TF_DIR) init && terraform -chdir=$(TF_DIR) plan && terraform -chdir=$(TF_DIR) apply -auto-approve

# Package dependencies layer
package-layer:
	mkdir -p $(DIST_DIR)/python
	pip install -r $(TF_DIR)/requirements-lambda.txt -t $(DIST_DIR)/python
	cd $(DIST_DIR) && zip -r dependencies.zip python && rm -rf python

# Package Lambda zips (ingest & transform)
package-ingest:
	cd src && zip -r ../$(DIST_DIR)/ingest.zip ingest_lambda common

package-transform:
	cd src && zip -r ../$(DIST_DIR)/transform.zip transform_lambda common


########################
# 			BEFORE RUNNING terraform apply RUN THIS:
# 			make package-layer package-ingest package-transform
# 			make terraform
########################