<!-- SKELETON: move to skills/aws-serverless/README.md and replace every TODO with your own writing (criterion 13). -->
# Deployment tracker API (AWS Lambda + HTTP API + DynamoDB, SAM)

<!-- TODO status badge for aws-serverless.yml (branch task/2026-11-29) -->

## Architecture
<!-- TODO Mermaid or ASCII diagram: client -> HTTP API -> 3 Lambda functions -> DynamoDB table; note which function has which IAM policy -->

## API
<!-- TODO table: method + path | what it does | example request | example response (one per route) -->

## How to run
<!-- TODO venv + pip install, pytest with coverage, cfn-lint, sam validate --lint, sam build (from skills/aws-serverless/) -->

## Design decisions
<!-- TODO in your own words:
     - key design (service + sk) and why no Scan
     - least privilege: which function gets which policy, and why
     - the Limit + FilterExpression gotcha and how list_handler handles it
     - why moto instead of a real AWS account for tests -->

## Cost estimate
<!-- TODO rough monthly cost for ~1,000 requests/day (Lambda, HTTP API, DynamoDB on-demand, CloudWatch Logs) and what the free tier covers -->

## What I learned
<!-- TODO 3 bullets -->
