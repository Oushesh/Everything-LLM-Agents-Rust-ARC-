## Folder: Coursera/KubernetesAutoScaling
   In the previous technology, we mentionned how to use Redpanda for event driven systems and transient problems to contain lag. 

## Explaining the Lag: 
   Now the lag containing has some limits it might run out of buffer. We can build a system on top of that to do Autoscaling aka. Scaling on demand. 

   One service provider or tool needed here could be: Kubernetes Autoscaling. 
   
   If the load reaches a given threshhold either prompt engineers to make system more efficient or perform autoscale on demand.


## Production Driven-Event Autoscaling work: 
   KEDA (Kubernetes Event-driven Autoscaling),
   which watches Redpanda/Kafka consumer lag and spins up extra consumer pods automatically instead of slcaing blindly on CPU or memory.

## How to Configure Threshold Logic:

## How do we build and tell the interviewer: 

## <TODO>: 
   Resilience Testing before Production (Great fit for an AI Agent)

## Interview-Ready One-liner
   "I would not put an LLM in the production autoscaling hot path-deterministic tools like KEDA should react to lag spieks in seconds. Where an AI agent shines is pre-production chaos testing and Day-2 tuning: firing 

## Complete this course today. and Google ADK completely. <Google Agent Development Kit>

## Interview Question: 
   How you actually configure it (Threshold Logic)

   Instead of "80% of Redpanda's disk capacity" (which is usually hundreds of gigabytes -- way too late to react!), you usually trigger autoscaling on per-parition lag count or oldest message age: 

   * Scale up: e.g., when average lag hits >= 100 messages per partition (or the oldest) unprocessed message is older  

   * Scale down: once lag returns to 0 and stays quiet for a cooldown window (e.g. 5 minutes), scale back down to 1 pod (or even 0) to save cloud costs.

## Watch the downstream bottleneck: 


## 1. Resilience Testing Before Production (Great fit for an AI Agent)

   Using an AI Agent in staging/CI to actively break your pipeline before a rollout is actually a strong, practical use case (essentially autonomous chaos engineering):


   Generate realistic bursts: 
   Given a schema change or new 
   
   
   



   


