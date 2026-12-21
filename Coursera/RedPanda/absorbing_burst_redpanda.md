## Situation:
   Lets say we have a data surge in the system or say Black Friday sale, suddenly there is huge amount of data that is being generated and 


## Testing Scenario: 
   To simulate Redpanda's transient spike buffering (backpressure absorption) with your exact: docker-compose.yml and sim.yaml, 

   * I will create a deliberate mismatch between producer speed and consumer speed, then watch Redpanda hold the backlog safely while your consumer drains it at its own steady pace -- with zero dropped events.


   We simulate the Burst via a script Burst.yaml:

   We keep sim.yaml genrates 5 events/s (200ms).
   To simulate a sudden bulk update (e.g. 5000 rows updated in Postgresql at once), we check with a burst.yaml that fires 5000 events as fast as possible. 

   (burst.yaml)