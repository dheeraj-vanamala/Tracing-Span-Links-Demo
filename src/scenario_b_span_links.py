import time
import json
import os
from opentelemetry import trace
from opentelemetry.trace.propagation.tracecontext import TraceContextTextMapPropagator
from common import configure_otel

# Initialize OTel
tracer = configure_otel("email-service")
propagator = TraceContextTextMapPropagator()

QUEUE_FILE = "queue.json"

def process_individually():
    if not os.path.exists(QUEUE_FILE):
        print("No queue file found. Run producer.py first.")
        return

    print("--- wake up: Processing Emails (Scenario B: Span Links 1:1) ---")
    
    with open(QUEUE_FILE, "r") as f:
        messages = json.load(f)

    # Process each message as a SEPARATE trace
    for msg in messages:
        headers = msg.get("trace_context", {})
        ctx = propagator.extract(headers)
        span_ctx = trace.get_current_span(ctx).get_span_context()
        
        # Create ONE link for this ONE message
        link = trace.Link(span_ctx)
        
        # Start a NEW trace for this specific email job
        with tracer.start_as_current_span(
            "send_email",
            kind=trace.SpanKind.CONSUMER,
            links=[link]
        ) as span:
            user_id = msg.get("user_id")
            span.set_attribute("user.id", user_id)
            print(f"Sending email for User {user_id}...")
            time.sleep(1.5) # Longer duration for visibility

    print("\n[Done] All emails sent.")
    
    # Wait for flush
    time.sleep(5)

if __name__ == "__main__":
    process_individually()
