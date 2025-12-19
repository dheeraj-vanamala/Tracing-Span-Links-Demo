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

def process_as_child():
    if not os.path.exists(QUEUE_FILE):
        print("No queue file found. Run producer.py first.")
        return

    print("--- wake up: Processing Emails (Scenario A: Parent/Child) ---")
    
    with open(QUEUE_FILE, "r") as f:
        messages = json.load(f)

    # Process each message
    for msg in messages:
        headers = msg.get("trace_context", {})
        
        # 1. Extract context
        ctx = propagator.extract(headers)
        
        # 2. THE MISTAKE: Using this context as the PARENT
        # This forces the backend to merge this new span into the OLD trace.
        with tracer.start_as_current_span(
            "send_email",
            context=ctx,         # <--- Parent/Child Relationship
            kind=trace.SpanKind.CONSUMER
        ) as span:
            user_id = msg.get("user_id")
            span.set_attribute("user.id", user_id)
            print(f"Sending email for User {user_id}...")
            time.sleep(1.5) # Longer duration for visibility

    print("\n[Done] All emails sent.")
    
    # Wait for flush
    time.sleep(5)

if __name__ == "__main__":
    process_as_child()
