#!/bin/bash
set -e

PROJECT_ROOT="$(cd "$(dirname "$0")/.." && pwd)"  # One level up from terraform_ingest
LAMBDA_FUNCTION_ZIP="process_lambda_package.zip"
LAYER_ZIP="lambda_layer.zip"
SRC_DIR="$PROJECT_ROOT/src"
REQUIREMENTS_FILE="$PROJECT_ROOT/requirements-lambda.txt"
TEMP_LAYER_DIR="python"

echo "=== Packaging Lambda Function ==="
rm -f $LAMBDA_FUNCTION_ZIP # remove old zip file

if [ -d "$SRC_DIR" ]; then
    # Include the src folder itself in the zip
    (cd "$PROJECT_ROOT" && zip -r "terraform_process/$LAMBDA_FUNCTION_ZIP" src)
    echo "Lambda function packaged into $LAMBDA_FUNCTION_ZIP (includes src/ folder)"
else
    echo "Error: Source directory $SRC_DIR does not exist"
    exit 1
fi

echo "=== Packaging Lambda Layer ==="
rm -rf $TEMP_LAYER_DIR $LAYER_ZIP # remove old zip file
mkdir -p $TEMP_LAYER_DIR # create temp dir

if [ -f "$REQUIREMENTS_FILE" ]; then
    echo "Installing Python dependencies from $REQUIREMENTS_FILE"
    pip install -r "$REQUIREMENTS_FILE" -t $TEMP_LAYER_DIR --upgrade --no-cache-dir
else
    echo "No requirements.txt found. Skipping dependency installation."
fi

if [ "$(ls -A $TEMP_LAYER_DIR)" ]; then
    zip -r "$LAYER_ZIP" $TEMP_LAYER_DIR
    echo "Lambda layer packaged into $LAYER_ZIP"
else
    echo "Warning: No dependencies installed, $LAYER_ZIP will be empty"
fi

rm -rf $TEMP_LAYER_DIR # remove temp dir
echo "=== Done ==="

# to run the bash file
# 1st provide permission
# chmod +x terraform_process/process_lambda_lib.sh
# cd terraform_process
# ./process_lambda_lib.sh
