# job_queue = []

# for i in range(0, len(job_queue)):
#     print(job_queue[i])
from rq import Queue
from redis_queue import redis_conn

job_queue = Queue(connection=redis_conn)