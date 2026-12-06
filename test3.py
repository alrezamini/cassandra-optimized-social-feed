from feed import FeedService
from datetime import datetime

def test_deliverable_5():
    print("\n" + "="*50)
    print("🧪 Deliverable 5: Personal Feed Comparison (Sara vs. Amin)")
    print("="*50)
    
    obj = FeedService()
    
    # Set a fixed reference time for a fair comparison
    ref_time = datetime.now()
    
    # ==========================================
    # 1. Run personalized feed for Sara (user_1)
    # ==========================================
    print("\n👩 --- Sara's Feed (user_1) - Interest: technology ---")
    feed_sara = obj.get_personalized_feed("user_1", ref_time=ref_time)
    
    print("Top 5 posts in Sara's feed:")
    for i, post in enumerate(feed_sara[:5]):
        print(f"  {i+1}. Topic: {post.topic:12} | Author: {post.author_id:12} | Time: {post.published_at.strftime('%H:%M')}")
        
    # ==========================================
    # 2. Run personalized feed for Amin (user_2)
    # ==========================================
    print("\n👨 --- Amin's Feed (user_2) - Interest: travel ---")
    feed_amin = obj.get_personalized_feed("user_2", ref_time=ref_time)
    
    print("Top 5 posts in Amin's feed:")
    for i, post in enumerate(feed_amin[:5]):
        print(f"  {i+1}. Topic: {post.topic:12} | Author: {post.author_id:12} | Time: {post.published_at.strftime('%H:%M')}")

if __name__ == "__main__":
    test_deliverable_5()