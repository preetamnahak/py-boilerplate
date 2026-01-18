### Setup

- `conda create -n uptime_ml_atlas python=3.12`

- `conda activate uptime_ml_atlas`

- `pip install -r requirements.txt`

### Run

- `python src`

The FastAPI server will start on `http://0.0.0.0:8000` (configurable in `config.yaml`)

### API Documentation

- Swagger UI: `http://localhost:8000/api/docs`
- ReDoc: `http://localhost:8000/api/redoc`
- OpenAPI JSON: `http://localhost:8000/api/openapi.json`

### Health Check

- Basic: `GET /api/v1/health`
- Detailed: `GET /api/v1/health/detailed`

## LogQL

{job="fluentbit"} | json | container_name =~ `^/uptime_ml_atlas.*` | line_format `{{.log}}` | json | unpack
