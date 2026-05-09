# Pet Rescue & Adoption Coordinator Agent

A prototype agent for Bengaluru-style pet rescue, adoption matching, emergency vets, and rescue logistics.

## What this project includes

- `Pet_Rescue_Agent/agent.py` — core logic for matching adopters, surfacing animals, finding emergency vets, and building rescue plans.
- `Pet_Rescue_Agent/app.py` — FastAPI service exposing agent endpoints for match, search, and rescue coordination.
- `Pet_Rescue_Agent/ingest.py` — example ingestion pipeline for embeddings and Elasticsearch indexing.
- `Pet_Rescue_Agent/vector_search.py` — optional Jina/OpenAI embedding loader, Chroma persistence, and Elasticsearch index helper.
- `Pet_Rescue_Agent/llm_provider.py` — OpenAI and AWS Bedrock wrapper for rescue summarization.
- `Pet_Rescue_Agent/crawler.py` — crawler scaffolding for rescue posts, missing-pet feeds, and vet listings.
- `Pet_Rescue_Agent/data.py` — sample records for shelters, animals, and 24×7 emergency vets.

## Key capabilities

- Match adopters to shelters and animals based on location, species, breed, age, and urgency.
- Surface available animals across organizations with curated summaries.
- Find nearest emergency veterinarians by city and area.
- Coordinate rescue logistics with a quick action plan for transport, pickup, and shelter handoff.

## Architecture

1. Data layer: structured shelter, animal, and vet records.
2. Retrieval layer: filters and semantic search using embeddings.
3. Agent layer: dedicated tools for adopter matching, vet lookup, and rescue planning.
4. API layer: fast endpoints to trigger matching, search, and coordination.

## Run locally

1. Create a Python environment:

```bash
cd Pet_Rescue_Agent
python -m venv .venv
. .venv/Scripts/activate
pip install -r requirements.txt
```

2. Add your API keys to `.env`:

```text
OPENAI_API_KEY=sk-...
ELASTICSEARCH_URL=http://localhost:9200
```

3. Start the app:

```bash
uvicorn app:app --reload --port 8080
```

4. Call the endpoints:

- `POST /match-adopter`
- `GET /animals`
- `GET /vets/emergency`
- `POST /coordinate-rescue`
- `POST /search`
- `POST /build-search-index`
- `POST /index-elasticsearch`
- `POST /rescue-brief`

## Embeddings and search

After creating `.env`, build the local vector index:

```bash
python ingest.py
```

Then use:

- `POST /search` to query the rescue knowledge base
- `POST /build-search-index` to re-create the local Chroma store
- `POST /index-elasticsearch` to sync the data into Elasticsearch

## Optional environment settings

- `EMBEDDING_PROVIDER=openai` or `EMBEDDING_PROVIDER=jina`
- `MODEL_PROVIDER=openai` or `MODEL_PROVIDER=bedrock`
- `MODEL_NAME=gpt-3.5-turbo` or your Bedrock-capable model ID
- `BEDROCK_MODEL_ID=...` (required for Bedrock)
- `AWS_REGION=us-west-2`
- `ELASTICSEARCH_URL=http://localhost:9200`

### AWS credential setup

For PowerShell, set AWS credentials without committing them to source control:

```powershell
$Env:AWS_DEFAULT_REGION = 'us-west-2'
$Env:AWS_ACCESS_KEY_ID = 'YOUR_ACCESS_KEY_ID'
$Env:AWS_SECRET_ACCESS_KEY = 'YOUR_SECRET_ACCESS_KEY'
$Env:AWS_SESSION_TOKEN = 'YOUR_SESSION_TOKEN'
$Env:MODEL_PROVIDER = 'bedrock'
$Env:BEDROCK_MODEL_ID = 'amazon.titan-xxx'
```

> Do not paste real AWS credentials into project files or repository history. Keep them in terminal environment variables or a secure secrets store.

## Demo script

A quick local check script is available at `demo.py`.

Run it from the `Pet_Rescue_Agent` folder after activating your Python environment:

```powershell
python demo.py
```

This script will:

- list available rescue tools
- print available animals and emergency vets
- run a sample adopter match
- attempt a Bedrock-powered rescue brief
- attempt a semantic search if the vector store is available

> Note: `rescue_brief` requires `MODEL_PROVIDER=bedrock` or `MODEL_PROVIDER=openai` and valid credentials.
> Semantic search requires `langchain-community` and a built vector store from `python ingest.py`.

## Extension areas

- **Open Crawler**: integrate a web crawler to collect real-time rescue posts from WhatsApp groups, missing-pet pages, shelter feeds and vet bulletins.
- **Jina embeddings**: use JinaAI or Jina flow to embed rescue narratives, animal profiles, and location-based feeds.
- **Chroma + Elastic**: persist rescue vectors locally with Chroma and optionally sync to Elasticsearch for hybrid search/agent retrieval.
- **Bedrock / EC2**: deploy the FastAPI service on EC2 and connect the agent to Bedrock LLMs for scalable emergency coordination.

## AWS Deployment

For hackathon use, deploy on AWS:

1. **EC2** — runs the FastAPI app
2. **Bedrock** — LLM calls for rescue briefs
3. **OpenSearch** (optional) — managed Elasticsearch

See [AWS_DEPLOYMENT.md](AWS_DEPLOYMENT.md) for step-by-step commands using AWS CLI.

## Deployment Status

✅ **EC2 Instance Launched Successfully**
- Instance ID: `i-03e6a3d4bcc3a3013`
- Public IP: `44.251.5.203`
- Region: `us-west-2`
- AMI: `ami-0640ac12c85f21746` (Ubuntu 22.04)

⚠️ **Current Issue**: The user-data script attempts to clone from GitHub, but the repository needs to be public or accessible. The API is not yet responding because the code couldn't be deployed.

### Next Steps to Complete Deployment:
1. **Make Repository Public**: Push your code to a public GitHub repository and update `deploy-on-ec2.sh` with the correct URL.
2. **Or Upload Code Manually**: Use SCP or AWS CLI to copy files to the instance.
3. **Test API**: Once code is deployed, test endpoints like:
   ```bash
   curl http://44.251.5.203:8080/animals?city=Bengaluru
   ```

### To Stop/Start Instance:
```bash
aws ec2 stop-instances --instance-ids i-03e6a3d4bcc3a3013 --region us-west-2
aws ec2 start-instances --instance-ids i-03e6a3d4bcc3a3013 --region us-west-2
```

### To Terminate Instance:
```bash
aws ec2 terminate-instances --instance-ids i-03e6a3d4bcc3a3013 --region us-west-2
```

## Optional environment settings

- `EMBEDDING_PROVIDER=openai` or `EMBEDDING_PROVIDER=jina`
- `ELASTICSEARCH_URL=http://localhost:9200`
- `MODEL_PROVIDER=openai` or `MODEL_PROVIDER=bedrock`

## Notes

This repository is a foundation. The current implementation is intentionally lightweight so it can be expanded into a full Bangalore rescue agent with multi-organization knowledge, live crawler data, and AWS-backed search.
