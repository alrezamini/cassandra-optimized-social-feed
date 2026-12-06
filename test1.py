import time
import tracemalloc
from feed2 import FeedService
from config import CELEBRITY_AUTHORS

def evaluate_performance():
    CELEBRITY_AUTHORS.add('user_2') 
    obj = FeedService()
    
    print("Running code and monitoring performance...")
    
    tracemalloc.start()
    start_time = time.perf_counter()

    t = obj.get_feed(
        user_id='user_1',
        limit=20,
    )

    for post in t:
        print(post.author_id, post.post_id, post.published_at)
    
    end_time = time.perf_counter()
    execution_time = (end_time - start_time) * 1000
    
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    
    current_mb = current / 10**6
    peak_mb = peak / 10**6


    print("\n" + "="*40)
    print("Two-Pointer (Generator) Performance Report")
    print("="*40)
    print(f"Execution Time: {execution_time:.2f} ms")
    print(f"Current Memory Usage: {current_mb:.4f} MB")
    print(f"Peak Memory Usage: {peak_mb:.4f} MB")
    print("="*40)

if __name__ == "__main__":
    evaluate_performance()