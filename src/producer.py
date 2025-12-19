import time
import json
import random
from opentelemetry import trace
from opentelemetry.trace.propagation.tracecontext import TraceContextTextMapPropagator
from common import configure_otel

# Initialize OTel
tracer = configure_otel("order-service")
propagator = TraceContextTextMapPropagator()

QUEUE_FILE = "queue.json"

def simulate_order(user_id):
    """Simulates a user placing an order."""
    
    # Start the request trace (Root Span)
    with tracer.start_as_current_span("process_order", kind=trace.SpanKind.SERVER) as span:
        span.set_attribute("user.id", user_id)
        span.set_attribute("order.amount", random.randint(10, 100))
        
        # Simulate meaningful work so it appears as a visible bar (1.5s)
        print(f"User {user_id}: Processing order...")
        time.sleep(1.5)
        print(f"User {user_id}: Done.")

        # Prepare message for the queue
        message = {
            "order_id": f"ord-{random.randint(1000, 9999)}",
            "user_id": user_id,
            "payload": "item_xyz"
        }

        # INJECT Trace Context into the message headers
        headers = {}
        propagator.inject(headers)
        message["trace_context"] = headers
        
        # Add event to span
        span.add_event("message_enqueued", attributes={"queue.name": "orders-queue"})

        return message

def main():
    messages = []
    users = ["Alice", "Bob", "Charlie", "Dave", "Eve"]

    print("--- Simulating 5 Concurrent User Orders (Longer Duration) ---")
    for user in users:
        msg = simulate_order(user)
        messages.append(msg)
    
    # "Push" to Queue (Save to file)
    with open(QUEUE_FILE, "w") as f:
        json.dump(messages, f, indent=2)
    
    print(f"\n[Orders Pushed] {len(messages)} messages written to {QUEUE_FILE}")
    print("Run the consumer script now.")
    
    # Wait for spans to flush
    time.sleep(5)

if __name__ == "__main__":
    main()
