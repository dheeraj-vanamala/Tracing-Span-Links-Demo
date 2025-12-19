# Span Links Demo: Parent-Child vs Span Links in Distributed Tracing

This repository demonstrates the difference between **Parent-Child relationships** and **Span Links** in OpenTelemetry, specifically for asynchronous queue-based systems.

## What This Demo Shows

This demo illustrates three scenarios:

1. **Scenario A (The Problem)**: Parent-Child relationships causing "phantom latency" in async systems
2. **Scenario B (The Solution)**: Span Links for 1:1 queue → worker patterns
3. **Scenario C (Advanced)**: Span Links for batch processing (Fan-In pattern)

## Quick Start

### Prerequisites

- Python 3.8+
- A [SigNoz Cloud account](https://signoz.io)

### Setup

1. **Clone and install dependencies:**
   ```bash
   git clone https://github.com/dheeraj-vanamala/Tracing-Span-Links-Demo
   cd Tracing-Span-Links-Demo
   pip install -r requirements.txt
   ```

2. **Configure SigNoz:**
   
   Get your ingestion details from SigNoz → Settings → Ingestion Settings
   
   ```bash
   export OTEL_EXPORTER_OTLP_ENDPOINT="https://ingest.{region}.signoz.cloud:443"
   export OTEL_EXPORTER_OTLP_HEADERS="signoz-access-token=YOUR_SIGNOZ_TOKEN"
   ```

### Running the Scenarios

#### Scenario A: The Problem (Parent-Child Metric Poisoning)

```bash
# 1. Generate orders
python src/producer.py

# 2. Wait 10-20 seconds (simulate queue delay)

# 3. Process with Parent-Child (BAD)
python src/scenario_a_parent_child.py
```

**What to observe in SigNoz:**
- Go to **Traces → List** → Filter by `service.name=order-service`
- Notice: Total trace duration = 10-20+ seconds (includes queue wait time)
- The checkout span itself is only ~1.5s, but the metric is poisoned

#### Scenario B: The Solution (Span Links 1:1)

```bash
# 1. Generate orders
python src/producer.py

# 2. Wait 10-20 seconds

# 3. Process with Span Links (GOOD)
python src/scenario_b_span_links.py
```

**What to observe in SigNoz:**
- Two separate traces: `order-service` (~1.5s) and `email-service` (~1.5s)
- No phantom latency!
- Click **Links** tab in email-service trace to jump to original order

#### Scenario C: Batch Processing (Fan-In)

```bash
# 1. Generate orders
python src/producer.py

# 2. Process as batch
python src/scenario_c_batch_links.py
```

**What to observe in SigNoz:**
- Single `batch-email-service` trace (~2s)
- **Links** tab shows 5 links to individual order traces
- Demonstrates N:1 relationship (impossible with Parent-Child)

## 📁 Project Structure

```
.
├── src/
│   ├── common.py                    # Shared OTel configuration
│   ├── producer.py                  # Simulates order creation
│   ├── scenario_a_parent_child.py   # BAD: Parent-Child (metric poisoning)
│   ├── scenario_b_span_links.py     # GOOD: Span Links (1:1)
│   └── scenario_c_batch_links.py    # ADVANCED: Batch Span Links (N:1)
├── requirements.txt
└── README.md
```

## Key Concepts

### Parent-Child Relationships
- **Use for:** Synchronous calls (HTTP, gRPC, database queries)
- **Limitation:** Child latency adds to parent duration
- **Problem:** Queue wait time pollutes user-facing metrics

### Span Links
- **Use for:** Asynchronous operations (queues, batch jobs, event streams)
- **Benefit:** Separate timelines preserve metric accuracy
- **Power:** Supports N:1 relationships (batch processing)

## Technical Details

### Context Propagation

The demo uses OpenTelemetry's `TraceContextTextMapPropagator`:

```python
# Producer: Inject trace context into message
propagator.inject(headers)
message["trace_context"] = headers

# Consumer: Extract and create link
ctx = propagator.extract(headers)
span_ctx = trace.get_current_span(ctx).get_span_context()
link = trace.Link(span_ctx)
```

### Service Names

- `order-service`: The producer (checkout API)
- `email-service`: The worker (1:1 processing)
- `batch-email-service`: The batch worker (N:1 processing)

## Viewing in SigNoz

1. **Traces List**: `Traces → List`
2. **Filter by service**: Use `service.name=order-service` or `service.name=email-service`
3. **View Links**: Click on a trace → **Span Details** → **Links** tab
4. **Navigate**: Click linked span IDs to jump between related traces

## Learn More

- [OpenTelemetry Span Links Specification](https://opentelemetry.io/docs/concepts/signals/traces/#span-links)
- [SigNoz Documentation](https://signoz.io/docs/)
