import time
import tracemalloc
from feed import FeedService
from config import CELEBRITY_AUTHORS

def evaluate_feed_performance():
    CELEBRITY_AUTHORS.add('user_2')
    
    obj = FeedService()
    
    print("Running code and monitoring...")

    tracemalloc.start()
    start_time = time.perf_counter()
    
    t = obj.get_feed(
        user_id='user_1',
        limit=20,
    )
    
    for x in t:
        print(x.author_id, x.post_id, x.published_at)
        

    end_time = time.perf_counter()
    execution_time = (end_time - start_time) * 1000
    
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    current_mb = current / 10**6
    peak_mb = peak / 10**6

    print("\n" + "="*45)
    print("get_feed Generator Performance Report")
    print("="*45)
    print(f"Execution Time: {execution_time:.2f} ms")
    print(f"Current Memory Usage: {current_mb:.4f} MB")
    print(f"Peak Memory Usage: {peak_mb:.4f} MB")

if __name__ == "__main__":
    evaluate_feed_performance()