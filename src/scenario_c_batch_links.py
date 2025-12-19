import time
import json
import os
from opentelemetry import trace
from opentelemetry.trace.propagation.tracecontext import TraceContextTextMapPropagator
from common import configure_otel

# Initialize OTel
tracer = configure_otel("batch-email-service")
propagator = TraceContextTextMapPropagator()

QUEUE_FILE = "queue.json"

def process_batch():
    if not os.path.exists(QUEUE_FILE):
        print("No queue file found. Run producer.py first.")
        return

    print("--- wake up: Processing Emails (Scenario C: Batch Span Links) ---")
    
    with open(QUEUE_FILE, "r") as f:
        messages = json.load(f)

    # 1. EXTRACT Links from all messages
    links = []
    print(f"Adding links for {len(messages)} messages...")
    
    for msg in messages:
        headers = msg.get("trace_context", {})
        ctx = propagator.extract(headers)
        span_ctx = trace.get_current_span(ctx).get_span_context()
        link = trace.Link(span_ctx)
        links.append(link)

    # 2. Start the Batch Span with all LINKS attached
    with tracer.start_as_current_span(
        "process_emails_batch", 
        kind=trace.SpanKind.CONSUMER,
        links=links
    ) as span:
        
        span.set_attribute("batch.size", len(messages))
        print(f"Processing batch of {len(messages)} emails...")
        time.sleep(2.0)  # Visible bar
        print("Done.")

    # Cleanup
    os.remove(QUEUE_FILE)
    print("\n[Done] Queue processed and cleared.")
    
    # Wait for flush
    time.sleep(5)

if __name__ == "__main__":
    process_batch()
