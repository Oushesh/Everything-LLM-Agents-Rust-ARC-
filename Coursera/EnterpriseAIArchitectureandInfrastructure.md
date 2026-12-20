# Enterprise AI Architecture and Infrastructure

Consider the scenario where you are building an application for Goldman Sachs.

As a Solutions Architect, you examine enterprise AI design principles, scaling constraints and ELT governance, cloud-native AI services and IaC, high-throughput storage, and reproducible data and model assets.

---

## 1. Enterprise AI Foundations and Scalability

## Cloud-Native AI Infrastructure

## Key Notes: What Distinguishes Enterprise AI Architecture from an Isolated Model Experiment?

- It integrates data pipelines, compute, models, governance, and business objectives so that everything is planned and cohesive.

## Scalability Constraints in Early AI Deployments

## The Role of the AI Architect

The AI Architect is the central leadership role responsible for designing the overarching technical vision, ensuring that data platforms, machine learning tools, and business applications form a cohesive ecosystem.

- **Strategic Orchestration:** Acting as the primary liaison between executive leadership, data science teams, and software engineering units to ensure unified progress toward business goals.
- **Technology Stack Selection:** Evaluating and selecting cloud providers, specialized machine learning frameworks, and data storage solutions that align with long-term enterprise strategy.
- **Governance Design:** Establishing the foundational rules for data access, ethical AI usage, and regulatory compliance, embedding these constraints directly into the technological infrastructure.
- **Future-Proofing Initiatives:** Monitoring the rapidly evolving AI landscape to anticipate necessary infrastructural pivots and prevent the enterprise from committing to obsolescent technologies.

## Data Ingestion Pipelines and Protocols

- **Multi-Source Integration** *(Multimodal or not?)*
  - Resilient connectors across legacy systems, cloud platforms, vendor APIs, IoT, and multimodal data sources.
- **Throughput Optimization** *(e.g., Rust, streaming capabilities, Rust vector types)*
  - Handling traffic spikes without dropping records or causing downstream latency.
- **Fault Tolerance Mechanisms**
  - How to implement: retry logic, dead-letter queues (DLQs), and schema-drift alerting.
- **Ingestion Security**
  - Ensuring that all data transferred from external sources to the enterprise boundary is encrypted and verified for integrity before entering the primary data environment.
  - Key considerations: encryption in transit vs. encryption at rest, and integrity verification before entering the primary environment.

---

## Case Study: Applying These Principles Top-Down

Let's say a company like Deloitte wants to implement an AI solution. How would we apply these principles?

### 1. Multi-Source Integration (Yes, Design for Multimodal)

In enterprise RAG, treating ingestion as "text-only" usually breaks when you encounter other forms of data:

- Scanned PDFs -> 
- Engineering diagrams
- Pictures / images
- Presentations (PowerPoint)
- Excel tables
- SharePoint / Confluence exports

**How to solve this:** Build connectors (via APIs or on top of APIs) with modality-aware normalization:

```text
RAW DATA → CONNECTOR → Refined Ingested Data → Processing & Downstream Pipelines
```

Every connector outputs a canonical document/chunk envelope with metadata (`source_id`, `destination_id`, `timestamp`, `hash_content`). From these specifications, we can build Pydantic models with FastAPI, pytest, and an abstract base class in Python:

```python
from abc import ABC, abstractmethod
from typing import Any, Literal

class Connector(ABC):
    source_id: str
    tenant_id: str
    source_type: Literal["Salesforce", "ServiceNow", "Sharepoint"]

    @abstractmethod
    async def extract(self, document: Any) -> Any:
        pass
```

### Sub-Technologies

- ** Connectors / CDC:** Change Data Capture
- ** Parsing / Multimodal Extraction:** Unstructured, Docling, PyMuPDF, Nougat, LayoutLM


### Connectors and CDC (Change Data Capture)

Python **Bytewax** offers an alternative to JVM-based Apache Spark / Apache Kafka / Apache Flink stacks. Bytewax is actively maintained and uses **Rust** under the hood via **PyO3** bindings.

- **Memory Efficiency:** 7× to 25× less memory usage than Apache Flink (TU Berlin benchmark).
- **Operational & Team Fit:** No need to maintain Apache Flink; lower memory footprint; ideal for ML/LLM teams that prefer a Pythonic workflow while still getting Rust-backed performance via PyO3 bindings.

### Example 1: Docker Compose Setup with PostgreSQL, Debezium, and a Python Worker

The key question is: *what does the Python worker need to handle?*

**Pipeline Flow:**

```text
PostgreSQL (Raw Data DB) → Debezium Connect → Redpanda → Python Consumer (Worker) → Qdrant (Vector DB)
```

> **Note:** Debezium is JVM-based, though having a Debezium certification is valuable on the job market.

**Project Structure:**

```text
cdc-rag/
├── docker-compose.yml
├── register-connector.json
└── consumer/
    ├── Dockerfile
    ├── requirements.txt
    └── worker.py
```

#### 1. `docker-compose.yml`

```yaml
services:
  postgres:
    image: postgres:16-alpine
    container_name: cdc-postgres
    environment:
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: postgrespassword
      POSTGRES_DB: rag_db
    command:
      - "postgres"
      - "-c"
      - "wal_level=logical"   # Required for Debezium WAL decoding
    ports:
      - "5432:5432"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres -d rag_db"]
      interval: 5s
      timeout: 5s
      retries: 5

  redpanda:
    image: redpandadata/redpanda:v24.2.4
    container_name: cdc-redpanda
    command:
      - redpanda
      - start
      - --overprovisioned
      - --smp=1
      - --memory=512M
      - --kafka-addr=internal://0.0.0.0:9092,external://0.0.0.0:19092
      - --advertise-kafka-addr=internal://redpanda:9092,external://localhost:19092
    ports:
      - "19092:19092"
    healthcheck:
      test: ["CMD-SHELL", "rpk cluster health | grep -E 'Healthy:.+true' || exit 1"]
      interval: 10s
      timeout: 5s
      retries: 5

  debezium:
    image: quay.io/debezium/connect:2.7.3.Final
    container_name: cdc-debezium
    depends_on:
      postgres:
        condition: service_healthy
      redpanda:
        condition: service_healthy
    environment:
      BOOTSTRAP_SERVERS: redpanda:9092
      GROUP_ID: 1
      CONFIG_STORAGE_TOPIC: my_connect_configs
      OFFSET_STORAGE_TOPIC: my_connect_offsets
      STATUS_STORAGE_TOPIC: my_connect_statuses
      CONFIG_STORAGE_REPLICATION_FACTOR: 1
      OFFSET_STORAGE_REPLICATION_FACTOR: 1
      STATUS_STORAGE_REPLICATION_FACTOR: 1
    ports:
      - "8083:8083"

  qdrant:
    image: qdrant/qdrant:latest
    container_name: cdc-qdrant
    ports:
      - "6333:6333"
    volumes:
      - qdrant_storage:/qdrant/storage

  python-consumer:
    build: ./consumer
    container_name: cdc-python-consumer
    depends_on:
      - redpanda
      - qdrant
    environment:
      KAFKA_BOOTSTRAP: redpanda:9092
      KAFKA_TOPIC: pg.public.documents
      QDRANT_URL: http://qdrant:6333
      COLLECTION_NAME: rag_docs
    restart: unless-stopped

volumes:
  qdrant_storage:
```

#### 2. Debezium Connector Config (`register-connector.json`)

### Example 2: Diagram and Architecture Setup

---

## Event-Driven RAG Ingestion (CDC Architecture)

Rather than polling transactional databases on a cron schedule—which adds unnecessary read I/O, increases staleness, and often misses hard deletes—this architecture uses **log-based Change Data Capture (CDC)** to keep the vector store synchronized with PostgreSQL in near real time.

Below is an end-to-end architecture for a `PostgreSQL → Debezium → Redpanda → Python/Bytewax (Worker) → Qdrant` CDC RAG pipeline.

### Architecture Overview

```mermaid
flowchart LR
    subgraph Source["Source Layer"]
        PG[("PostgreSQL 16<br/>public.documents")] --> WAL["WAL Stream<br/>pgoutput"]
    end

    subgraph Streaming["CDC & Event Broker"]
        WAL -->|"logical decoding"| DBZ["Debezium Connect<br/>Slot: debezium_rag_slot"]
        DBZ -->|"JSON envelope<br/>op: c / u / d / r"| RP[["Redpanda Topic<br/>pg.public.documents"]]
    end

    subgraph Ingestion["Stream Processing (Python / Bytewax)"]
        RP -->|"manual offset commit"| WK["Python Consumer"]
        WK -->|"c / u / r"| HG{"SHA-256<br/>Content Hash Gate"}
        HG -->|"text changed"| EM["Embedding Model<br/>bge-small-en-v1.5"]
        HG -->|"unchanged"| SKIP(["Skip Re-embedding"])
        WK -->|"on retry exhaustion"| DLQ[["Dead-Letter Queue"]]
    end

    subgraph Storage["Vector Store"]
        EM -->|"idempotent uuid5 upsert"| QD[("Qdrant<br/>rag_docs")]
        WK -->|"d or pre-u:<br/>delete by source_id"| QD
    end
```

Below are the diagrams for the different systems:

1. Implementation of techniques like `content_hash` to skip unnecessary re-embedding and how failed events route to a Dead-Letter Queue (DLQ).

![CDC RAG Flow](docs/cdc-rag-flow.svg)

*Interactive version (toggle INSERT / UPDATE / DELETE paths): [Launch Live Diagram →]()*

### Design Principles and Enterprise Trade-Offs

| Capability | Architectural Choice | Business / Operational Impact |
| :--- | :--- | :--- |
| **Low-Overhead Capture** | Debezium reading PostgreSQL WAL (`wal_level=logical`) | Avoids polling queries against the primary transactional DB and captures changes from app writes, migrations, and bulk imports alike. |
| **Freshness & Compliance** | Propagates `c` (create), `u` (update), and `d` (delete) events | Enables near real-time retrieval freshness and supports GDPR-style deletion sync by removing deleted records from Qdrant. |
| **Cost Control** | SHA-256 `content_hash` gate before embedding | Skips re-embedding on no-op updates (e.g., metadata or counter changes), lowering API/GPU spend. |
| **Idempotency & Reliability** | Indexed `source_id` cleanup + deterministic `uuid5(source_id, chunk_index)` + manual Kafka offset commits | Prevents ghost chunks on shrinking documents, avoids duplicate vectors during retries, and isolates poison-pill payloads in a DLQ. |
| **Operational Trade-Off** | Introduces Redpanda + Debezium Connect + replication slot monitoring | Best suited for multi-consumer fan-out, strict delete sync, or high-churn datasets; for small, low-churn corpora, a lightweight `updated_at` poller or `LISTEN/NOTIFY` queue is typically cheaper to operate. |

### Example 3

### References

- [Python Streaming: Bytewax vs. Flink](https://llms3.com/guides/python-streaming-bytewax-flink)
- [Debezium for MySQL (Udemy Course)](https://www.udemy.com/course/debezium-for-mysql/?srsltid=AY6E963Tm9jkzXWbZIy-wLdtNTbah2C99_DhVXzc9ZP7GoF0T_gkPVPb)

---

## Case Study: VLM-as-Parser (Image → Markdown / JSON / Structured Fields)

A counterintuitive 2026 finding worth dropping in your Deloitte interview: tiny domain-specific OCR-VLMs (≤ 1.2B parameters) now beat massive general-purpose VLMs on **OmniDocBench v1.6**.

| Model | Size | License | OmniDocBench / Benchmark | Best Use Case & Hardware |
| :--- | :--- | :--- | :--- | :--- |
| **TeleOCR** | 1.2B | Apache 2.0 | 96.91 (v1.6) | Highest published clean-document score in a tiny footprint |
| **OvisOCR2** | ~0.85B | Apache 2.0 | 96.47–96.58 (v1.6) | Accuracy-per-GB leader; fits on a ~6 GB GPU (~1.7 GB BF16) |
| **PaddleOCR-VL 1.6** | ~0.96B | Apache 2.0 | 96.33–96.34 (v1.6) | Best production multilingual workhorse (100+ languages, scans, seals, charts); ~6 GB GPU |
| **GLM-OCR** | 0.9B–1.3B | MIT | 94.62–95.22 (v1.5/v1.6) | Clean MIT license, great tables/formulas, Ollama/GGUF/vLLM ready (~8 GB GPU) |
| **Unlimited-OCR** | 3.34B | MIT | 32K long-context | Multi-page one-shot parsing (~12 GB GPU) |
| **DeepSeek-OCR 2** | ~3B | Apache 2.0 | 90.25 (v1.6) | Vision-token compression for ultra-cheap bulk archive ingestion |
| **Gemini 3 Pro** | Closed API | Proprietary | 92.91 (v1.6) | Zero-infra API fallback for messy layouts & complex reasoning |
| **Qwen3-VL-235B** | 235B | Apache 2.0 | 89.78 (v1.6) | Schema-guided JSON extraction & complex chart reasoning (multi-GPU) |
| **GPT-5.2** | Closed API | Proprietary | 86.59 (v1.6) | API reasoning/extraction when you don't want to self-host |


## Storytelling: 
   Phase 1 (MVP - Cron/Batch Ingestion): "
   We started pragmatically with a scheduled cron job doing offline batch ingestion against PostgeSQL. That got the RAG system live quicklty without exra broker infrastructure.

   The Bottleneck: " As the data grew two problems surfaced: bulk updates triggered polling queries and embedding API rate-limit spikes, and our batch job struggled to cleanly track hard deletes and keep answers fresh between runs."


   Phase 2 (Production - CDC + Redpanda): To fix the latency issue when doing massive updates we use Debezium + Redpanda + Python Bytewax as a CDC RAG pipeline.



## Reference: 
   https://dev.to/mohhddhassan/how-debezium-uses-postgresql-wal-for-change-data-capture-3l19
