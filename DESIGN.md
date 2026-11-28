## 1. Architecture

The system consumes company events from RabbitMQ, generates local embeddings from business descriptions, stores company data and vectors in PostgreSQL with pgvector, and exposes a FastAPI endpoint for similarity recommendations.

The main components are:

- **RabbitMQ Consumer:** Receives company upsert events.
- **Embedding Model:** Uses a local open-source embedding model.
- **PostgreSQL:** Stores company metadata and embeddings.
- **pgvector:** Performs nearest-neighbour similarity search.
- **FastAPI:** Provides a REST endpoint for the portal.

## 2. Decisions

### Embedding Model

I chose `BAAI/bge-small-en-v1.5` because it is relatively lightweight and suitable for CPU inference. It avoids paid API dependencies and keeps embeddings reproducible locally.

### Database

PostgreSQL with pgvector keeps company records and embeddings in the same database. This simplifies deployment and allows similarity search to happen directly within SQL.

### Duplicate Events and Updates

The registration number is the primary key. Duplicate events are handled through upserts. The `updatedAt` timestamp is used to prevent older events from overwriting newer records.

### Similarity Search

Cosine distance is used to retrieve similar companies. The company itself is excluded from recommendations and results are ordered by similarity.

## 3. Assumptions

- The registration number uniquely identifies a company.
- Company business descriptions are the primary source for similarity.
- Some company descriptions or industry values may be missing.
- Events may be duplicated or delivered out of order.
- Recommendations are initially based on business similarity, not creditworthiness.

## 4. Scaling to 10x Volume

If volume increases tenfold, I would:

- Batch embedding generation.
- Use asynchronous processing with controlled concurrency.
- Add retry limits and a dead-letter queue.
- Add monitoring for queue depth, processing errors and latency.
- Add pgvector indexes and benchmark query performance.
- Tune database connections and introduce connection pooling.
- Consider separating ingestion and API workloads.
- Deploy multiple consumer instances with safe concurrency controls.

## 5. Limitations

- Recommendation quality depends on the quality of company descriptions.
- The first version does not use a feedback loop from users.
- Some records may have incomplete business information.
- The similarity score is not a calibrated probability.
- Embedding inference may add ingestion latency.

## 6. Further Work

With more time, I would evaluate recommendation quality using a labelled dataset, compare embedding models, test hybrid semantic and industry-based matching, measure latency at realistic scale, and improve monitoring and resilience.
