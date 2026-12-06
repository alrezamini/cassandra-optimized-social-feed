from datetime import datetime
from feed import FeedService

def test_determinism():
    obj = FeedService()
    
    # 1. Set a fixed reference time
    fixed_ref_time = datetime(2026, 11, 14, 12, 0, 0) # A fixed date and time
    
    # 2. First run
    feed_1 = obj.get_personalized_feed("user_1", ref_time=fixed_ref_time)
    ids_1 = [p.post_id for p in feed_1]
    
    # 3. Second run
    feed_2 = obj.get_personalized_feed("user_1", ref_time=fixed_ref_time)
    ids_2 = [p.post_id for p in feed_2]
    
    # 4. Compare and assert
    assert ids_1 == ids_2, "❌ Failed: Output is not deterministic!"
    print("\n✅ Success: Determinism verified. Both runs produced the exact same order.")

if __name__ == "__main__":
    test_determinism()