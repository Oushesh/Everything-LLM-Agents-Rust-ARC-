## Consumer Script (slow_consumer.py)
# This script simulates the slow PostgresQL database.

import json
import os
import time
from confluent_kafka import Consumer

DELAY_SEC = float(os.getenv("CONSUMER_DELAY_SEC", "0.05"))

consumer = Consumer(
   {
    "bootstrap.servers": "localhost:19092",
    "group.id": "rag-worker-group",
    "auto.offset.reset": "earliest",
    "enable.auto.commit": False,  # Commit only after processing
}
)

consumer.subscribe(["events.raw"])
# Now all the slow consumer is consuming the data from the kafka messages or topics being published.consumer

processed = 0

print ("Listening to events.raw")


try:
    while True:
        msg = consumer.poll(1.0)

        if msg is None:
            continue
        if msg.error():
            print("Error: ", msg.error())
            continue

        event = json.loads(msg.value())
        
        # Simulate slow embedding API call
        # Here we could call the function of the embedding call that helps solve the embedding or injest the data and perform some operations
        time.sleep(DELAY_SEC)

        processed +=1
        consumer.commit (message=msg,asynchronous=False)

        if processed % 100 ==0:
            print(f"Processed {processed} | last_offset={msg.offset()} | key={msg.key().decode()}")
finally: 
    consumer.close()     

