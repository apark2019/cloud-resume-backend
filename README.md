# Cloud Resume Backend (SAM)

Serverless backend for visitor counter:
- DynamoDB (PAY_PER_REQUEST)
- Lambda (Python 3.11)
- HTTP API Gateway (/visits)
- CORS scoped to your CloudFront URL

## Run tests locally
```bash
python3 -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
pytest -q
```

## Deploy with SAM
```bash
sam build
sam deploy --guided
```
Use:
- Region: us-east-2
- CorsOrigin: https://d2kzek0wwu1dnf.cloudfront.net
