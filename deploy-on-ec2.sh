#!/bin/bash
# Deploy Pet Rescue Agent on EC2

set -e

echo "=== Pet Rescue Agent EC2 Deployment ==="

# Update system
sudo apt update
sudo apt install -y python3-pip python3-venv git curl

# Clone repository
cd /home/ubuntu
git clone https://github.com/RakeshKumar045/Pet_Rescue_OpenClawer_AWS_Agent_Hackthon_Offline_Bangalore.git || true
cd Pet_Rescue_OpenClawer_AWS_Agent_Hackthon_Offline_Bangalore_Elastic

# Create Python virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install Python dependencies
pip install --upgrade pip
pip install -r requirements.txt

echo "=== Deployment Complete ==="
echo "To start the app, run:"
echo "source .venv/bin/activate"
echo "export AWS_DEFAULT_REGION='us-west-2'"
echo "export MODEL_PROVIDER='bedrock'"
echo "export BEDROCK_MODEL_ID='amazon.titan-text-lite-v1'"
echo "uvicorn app:app --host 0.0.0.0 --port 8080"
