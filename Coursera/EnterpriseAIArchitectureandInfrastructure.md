## Enterpsie AI Architecture and Infrastructure
   Consider the fact that you are building an application for Goldman Sachs: 

   As a solutions architect you examine enterprise AI design principles, scaling constraints and ELT Governance, cloud-native AI services and IaC, high-thoughput storage and reproducible data and model assets.

## 1. Enterprise AI Foundations and Scalability: 
   
   

## Cloud-Native AI Infrastructure

## Important Key Notes: What distinguishes enterprise AI architecture from an isolated model experiment? 
   
   * It integrates data pipelines, compute, models, governance and buiness objectives. So everything is planned.


## Scalability Constraints in Early AI Deployments: 
   

## The ROle of the AI Architect:
   The AI Architect is the central leadership role responsbile for designing the overarching technical vision, ensuring that data platforms, machine learning tools, and business applications from a cohesive ecosystem.

   * Strategic Orchestration: Acting as the primary liason between executive leadership, data science teams, and software engineering units to ensure unified progress toward business goals.


   * Technology Stack Selection: Evaluating and selecting cloud providers, specialized machine learning frameworks, and data storage solutions that align with long-term enterprise strategy.

   * Government Design: Establishing the foundational rules for data access, ethical AI usage and regulatory compliance, embedding these constraints directly into the the technolgical infrastructure.

   * Future-Proofing Initiatives: monitoring the rapidly evolving AI landscape to anticipate necessary infrastural pivots and prevent the enterprise from committing to obsolescent technologies.


## Data Ingestion Pipelines and Protocols: 
   * Multi-Source Integration -> Multimodal or not? 
     * Resilient connectors across legacy, cloud, vendor APIs, IoT and multimodal or not ?? 



   * Throughput optimisation -> Rust, Streaming Capabilities (rust vector type)

    Handling Spikes without dropping records or causing downstream latency. 

   * Fault Tolerance Mechanisms 
     How to implement ? (Retry Logix, dead-letter queues, schema-drift alerting)

   * Ingestion Security: 
      how to ensure security? Ensuring that all data transferred from external sources to the enterprise boundary is encrypted and verified for integrity before entering the primary data environment.

      For security we know we have to encrypt data. 
      Do I go for encryption in transit or encrpytion at rest, 
      integrity verification before entering the primary environment.




## Case Study How would we apply those principles on the technologies top-down ? 

   Lets say a company like Deloitte would want to implement an AI solution how would we do that ? 

   1. Multi-Source Integration (Yes, design for multimodal)
      In enterprise RAG, treating ingestion as "text-only" usually breaks when you have other forms of data:

      scanned PDFs, 
      enginering diagrams 
      pictures
      presentations (powerpoint) 
      Excel tables 
      SharePoint/Confluence exports.

      How to solve this? Connectors -> Just APIs or build on APIs. sort of modality-aware normalisaiton 

      RAW DATA-> CONNECTOR -> Refined Ingested Data -> Process and further processes.

      Every connetor outpus a canonical document/chunk envelope with metada (source_id, destination_id, timsetamp, hash_content) -> from here create a pydantic class 

      From those specs create a pydantic class with fastapi, pytest, baseclass etc.. python

      ```
      python
      from collections import List
      from type import Any
      from abstractclass import ABC
      class Connector(ABC):
         source_id:str
         tenant_id: str
         source_type:Literal["Salesforce", "ServiceNow", "Sharepoint"]
         
         @abstractmethod
         async def extract(self, document: Any) -> Any:
            pass 
            
      ```

### Sub-technologies:
      * Connectors/CDC: Change Data Capture 
      * Parsing/Multimodal Extraction: Unstructured, Docling, PyMuPDF,Nougat, layoutlm

      * 

### Connectors and CDC: Change Data Capture. 
    Python Bytewax changed from JVM and apache Spark and apache Kafka sytem. The Bytewax framework is pretty recent and not deprecated (active management) and underlying library is PyO3 and rust. 

    Advantages of Bytewax: 7 to 25 times less memory than Apache Flink. (TU Berlin)

    Advantages we had was: no need to maintain Apache Flink and we use less memory compared to the others. Team of ML, LLM People, so pythonic way of doing things is preferred.

    Second, bytewax uses Rust as Backend -> PyO3 Bindings here.

    ```
    ```
    


### Example 1: Setup of a Docker Compose Setup with Postgres, Debezium and a python worker

    The next question is what the python worker needs to handle? 

    The main presentation diagram is: PostgreSQL (DB) of Raw Data -> Debezium Connect -> Redpanda -> Python Consumer (python script to do operations) -> Qdrant (Vector DB)

   Option was Debezium -> The problem is its based on JVM
   I have Debezium Certificate to get the job.


     ```
     cdc-rag/
      ├── docker-compose.yml
      ├── register-connector.json
      └── consumer/
         ├── Dockerfile
         ├── requirements.txt
         └── worker.py
     ```
     
     1. docker-compose.yml
     ```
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

     2. Debezium Connector Config(register-connector.json)


### Example 2: Diagram and Architecture Setup
   

## Event-Driven RAG Ingestion (CDC Architecture)

Rather than polling transactional databases on a cron schedule—which adds unnecessary read I/O, increases staleness, and often misses hard deletes—this architecture uses **log-based Change Data Capture (CDC)** to keep the vector store synchronized with PostgreSQL in near real time.

Below is an end-to-end architecture for a Postgresql -> Debezium -> Redpanda -> Python/Bytewax (Worker) -> Qdrant CDC RAG pipeline

### Architecture Overview

```mermaid
flowchart LR
    subgraph Source["Source Layer"]
        PG[(PostgreSQL 16\npublic.documents)] --> WAL[WAL Stream\npgoutput]
    end

    subgraph Streaming["CDC & Event Broker"]
        WAL -->|logical decoding| DBZ[Debezium Connect\nSlot: debezium_rag_slot]
        DBZ -->|JSON envelope\nop: c / u / d / r| RP[[Redpanda Topic\npg.public.documents]]
    end

    subgraph Ingestion["Stream Processing (Python / Bytewax)"]
        RP -->|manual offset commit| WK[Python Consumer]
        WK -->|c / u / r| HG{SHA-256\nContent Hash Gate}
        HG -->|text changed| EM[Embedding Model\nbge-small-en-v1.5]
        HG -->|unchanged| SKIP([Skip Re-embedding])
        WK -->|on retry exhaustion| DLQ[[Dead-Letter Queue]]
    end

    subgraph Storage["Vector Store"]
        EM -->|idempotent uuid5 upsert| QD[(Qdrant\nrag_docs)]
        WK -->|d or pre-u:\ndelete by source_id| QD
    end
    ```

    Below are the diagrams for the different systems: 

    1. Implementation of skills like "content_hash" to skip unnecessary re-embedding and how failed event route to a Dead-Letter Queue (DLQ) 

    
![CDC RAG Flow](docs/cdc-rag-flow.svg)
*Interactive version (toggle INSERT / UPDATE / DELETE paths): [Launch Live Diagram →]()*


### Design Principles and Enterprise Trade-Offs
    
    ```
    | Capability | Architectural Choice | Business / Operational Impact |
| :--- | :--- | :--- |
| **Low-Overhead Capture** | Debezium reading PostgreSQL WAL (`wal_level=logical`) | Avoids polling queries against the primary transactional DB and captures changes from app writes, migrations, and bulk imports alike. |
| **Freshness & Compliance** | Propagates `c` (create), `u` (update), and `d` (delete) events | Enables near real-time retrieval freshness and supports GDPR-style deletion sync by removing deleted records from Qdrant. |
| **Cost Control** | SHA-256 `content_hash` gate before embedding | Skips re-embedding on no-op updates (e.g., metadata or counter changes), lowering API/GPU spend. |
| **Idempotency & Reliability** | Indexed `source_id` cleanup + deterministic `uuid5(source_id, chunk_index)` + manual Kafka offset commits | Prevents ghost chunks on shrinking documents, avoids duplicate vectors during retries, and isolates poison-pill payloads in a DLQ. |
| **Operational Trade-Off** | Introduces Redpanda + Debezium Connect + replication slot monitoring | Best suited for multi-consumer fan-out, strict delete sync, or high-churn datasets; for small, low-churn corpora, a lightweight `updated_at` poller or `LISTEN/NOTIFY` queue is typically cheaper to operate. |
    ```


### Example 3: 




### Reference: 
    * https://llms3.com/guides/python-streaming-bytewax-flink
    *  https://www.udemy.com/course/debezium-for-mysql/?srsltid=AY6E963Tm9jkzXWbZIy-wLdtNTbah2C99_DhVXzc9ZP7GoF0T_gkPVPb

    * 







## Case Study: 
   For VLM-as-parser (Image -> Markdown/JSON/Structured Fields)

   A counterintuitive 2026 finding worth dropping in your Deloitte interview: tiny domain-specific OCR-VLMS (<=1.2B parameters) now beat massive general-purpose VLMs on OmniDocBench v1.6.

   
   ```
   Model	Size	License	OmniDocBench / Benchmark	Best Use Case & Hardware
TeleOCR	1.2B	Apache 2.0	96.91 (v1.6)	Highest published clean-document score in a tiny footprint
OvisOCR2	~0.85B	Apache 2.0	96.47–96.58 (v1.6)	Accuracy-per-GB leader; fits on a ~6 GB GPU (~1.7 GB BF16)
PaddleOCR-VL 1.6	~0.96B	Apache 2.0	96.33–96.34 (v1.6)	Best production multilingual workhorse (100+ languages, scans, seals, charts); ~6 GB GPU
GLM-OCR	0.9B–1.3B	MIT	94.62–95.22 (v1.5/v1.6)	Clean MIT license, great tables/formulas, Ollama/GGUF/vLLM ready (~8 GB GPU)
Unlimited-OCR	3.34B	MIT	32K long-context	Multi-page one-shot parsing (~12 GB GPU)
DeepSeek-OCR 2	~3B	Apache 2.0	90.25 (v1.6)	Vision-token compression for ultra-cheap bulk archive ingestion
Gemini 3 Pro	Closed API	Proprietary	92.91 (v1.6)	Zero-infra API fallback for messy layouts & complex reasoning
Qwen3-VL-235B	235B	Apache 2.0	89.78 (v1.6)	Schema-guided JSON extraction & complex chart reasoning (multi-GPU)
GPT-5.2	Closed API	Proprietary	86.59 (v1.6)	API reasoning/extraction when you don't want to self-host
   ```