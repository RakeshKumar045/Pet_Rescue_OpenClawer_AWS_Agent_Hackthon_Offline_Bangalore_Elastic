# AWS Deployment Guide for Pet Rescue Agent

## Prerequisites

- AWS credentials set in PowerShell (temporary ones from hackathon)
- AWS CLI installed and configured
- EC2 key pair created in us-west-2

## Step 1: Create an EC2 instance

```powershell
# Set variables
$INSTANCE_NAME = "pet-rescue-agent"
$REGION = "us-west-2"
$AMI_ID = "ami-0c55b159cbfafe1f0"  # Ubuntu 20.04 LTS in us-west-2
$INSTANCE_TYPE = "t3.medium"
$KEY_NAME = "your-key-pair-name"

# Create security group
aws ec2 create-security-group `
  --group-name pet-rescue-sg `
  --description "Security group for Pet Rescue Agent" `
  --region $REGION

# Authorize inbound rules
aws ec2 authorize-security-group-ingress `
  --group-name pet-rescue-sg `
  --protocol tcp `
  --port 8080 `
  --cidr 0.0.0.0/0 `
  --region $REGION

aws ec2 authorize-security-group-ingress `
  --group-name pet-rescue-sg `
  --protocol tcp `
  --port 22 `
  --cidr 0.0.0.0/0 `
  --region $REGION

# Launch instance
aws ec2 run-instances `
  --image-id $AMI_ID `
  --instance-type $INSTANCE_TYPE `
  --key-name $KEY_NAME `
  --security-groups pet-rescue-sg `
  --region $REGION `
  --tag-specifications "ResourceType=instance,Tags=[{Key=Name,Value=$INSTANCE_NAME}]"

# Get the public IP
aws ec2 describe-instances `
  --region $REGION `
  --filters "Name=tag:Name,Values=$INSTANCE_NAME" `
  --query 'Reservations[0].Instances[0].PublicIpAddress' `
  --output text
```

## Step 2: SSH into EC2 and deploy

```powershell
# SSH into instance (replace with your public IP)
ssh -i "your-key-pair.pem" ubuntu@<PUBLIC_IP>

# Once inside EC2:
sudo apt update
sudo apt install -y python3-pip python3-venv git

# Clone the repo
git clone https://github.com/RakeshKumar045/AI_ML_DL_NLP_LLM_2024.git
cd AI_ML_DL_NLP_LLM_2024/Pet_Rescue_Agent

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Set AWS credentials (do NOT paste raw credentials in a real production setup)
export AWS_DEFAULT_REGION="us-west-2"
export AWS_ACCESS_KEY_ID="YOUR_KEY"
export AWS_SECRET_ACCESS_KEY="YOUR_SECRET"
export AWS_SESSION_TOKEN="YOUR_TOKEN"
export MODEL_PROVIDER="bedrock"
export BEDROCK_MODEL_ID="amazon.titan-text-lite-v1"

# Run the app
uvicorn app:app --host 0.0.0.0 --port 8080
```

## Step 3: Test the endpoint

From your local PowerShell:

```powershell
# Test the API (replace with EC2 public IP)
$IP = "<PUBLIC_IP>"
curl -X GET "http://$IP:8080/animals?city=Bengaluru"
curl -X GET "http://$IP:8080/tools"
```

## Step 4: Optional—Use AWS OpenSearch instead of local Elasticsearch

```powershell
# Create OpenSearch domain via AWS Console or CLI:
aws opensearchservice create-domain `
  --domain-name pet-rescue-search `
  --engine-version OpenSearch_2.3 `
  --instance-type t3.small.search `
  --instance-count 1 `
  --region us-west-2

# Update app environment variable
export ELASTICSEARCH_URL="https://<OPENSEARCH_DOMAIN_ENDPOINT>:443"
```

## Using AWS CLI to manage resources

### Check running instances
```powershell
aws ec2 describe-instances --region us-west-2 --filters "Name=instance-state-name,Values=running"
```

### Stop instance
```powershell
aws ec2 stop-instances --instance-ids i-xxxx --region us-west-2
```

### Terminate instance
```powershell
aws ec2 terminate-instances --instance-ids i-xxxx --region us-west-2
```

### Check Bedrock models available
```powershell
aws bedrock list-foundation-models --region us-west-2
```

## Notes

- Use Bedrock for LLM calls (already integrated in `llm_provider.py`)
- Keep AWS credentials in terminal env vars only, not in code
- For production, use IAM roles for EC2 instead of hardcoded credentials
- The 12-hour session token will expire; renew it or use permanent credentials
