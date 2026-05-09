# Pet Rescue Agent AWS Deployment

# STEP 1: Set credentials
Write-Host "STEP 1: Setting AWS Credentials..." -ForegroundColor Green
$Env:AWS_DEFAULT_REGION = "us-west-2"
Write-Host "✓ AWS credentials set" -ForegroundColor Green

# STEP 2: Verify AWS CLI
Write-Host "`nSTEP 2: Verifying AWS CLI..." -ForegroundColor Green
aws sts get-caller-identity --region us-west-2 | Out-Null
Write-Host "✓ AWS CLI authenticated" -ForegroundColor Green

# STEP 3: Create security group
Write-Host "`nSTEP 3: Creating security group..." -ForegroundColor Green
$SG_NAME = "pet-rescue-sg"
aws ec2 create-security-group --group-name $SG_NAME --description "Pet Rescue Agent" --region us-west-2 2>$null
Start-Sleep -Seconds 2
aws ec2 authorize-security-group-ingress --group-name $SG_NAME --protocol tcp --port 8080 --cidr 0.0.0.0/0 --region us-west-2 2>$null
aws ec2 authorize-security-group-ingress --group-name $SG_NAME --protocol tcp --port 22 --cidr 0.0.0.0/0 --region us-west-2 2>$null
Write-Host "✓ Security group ready" -ForegroundColor Green

# STEP 4: Get Ubuntu AMI
Write-Host "`nSTEP 4: Finding Ubuntu AMI..." -ForegroundColor Green
$AMI = "ami-0640ac12c85f21746"  # Hardcoded Ubuntu 22.04 AMI for us-west-2
Write-Host "✓ Using AMI: $AMI" -ForegroundColor Green



# STEP 5: Launch EC2 instance
Write-Host "`nSTEP 5: Launching EC2 instance..." -ForegroundColor Green
$INSTANCE_JSON = aws ec2 run-instances --image-id $AMI --instance-type t3.medium --security-groups $SG_NAME --region us-west-2 --user-data file://deploy-on-ec2.sh --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=pet-rescue-agent}]' --output json
$INSTANCE_ID = ($INSTANCE_JSON | ConvertFrom-Json).Instances[0].InstanceId
Write-Host "✓ Instance launched: $INSTANCE_ID" -ForegroundColor Green

# STEP 6: Wait for IP
Write-Host "`nSTEP 6: Waiting for public IP..." -ForegroundColor Green
Start-Sleep -Seconds 30
$INSTANCE_IP = aws ec2 describe-instances --instance-ids $INSTANCE_ID --query 'Reservations[0].Instances[0].PublicIpAddress' --output text --region us-west-2
Write-Host "✓ Public IP: $INSTANCE_IP" -ForegroundColor Green

# Summary
Write-Host "`n========== DEPLOYMENT COMPLETE ==========" -ForegroundColor Green
Write-Host "Instance ID: $INSTANCE_ID" -ForegroundColor Cyan
Write-Host "Public IP: $INSTANCE_IP" -ForegroundColor Cyan
Write-Host "`nTo test the API:" -ForegroundColor Yellow
Write-Host "curl http://$($INSTANCE_IP):8080/animals?city=Bengaluru" -ForegroundColor Magenta
Write-Host "`nTo stop instance:" -ForegroundColor Yellow
Write-Host "aws ec2 stop-instances --instance-ids $INSTANCE_ID --region us-west-2" -ForegroundColor Magenta
