from feed import FeedService
from db_connect import get_db_session
from sql.inserts import INSERT_POST
from datetime import datetime, timedelta

def create_trap_posts():
    with get_db_session() as session:
        old_time = datetime.now() - timedelta(hours=60)
        insert_stmt = session.prepare(INSERT_POST)
        session.execute(
            insert_stmt, 
            ("user_2", old_time.date(), old_time, "old_post_60h", "Trap: Old Post", "technology")
        )
        
        new_time = datetime.now() - timedelta(hours=1)
        session.execute(
            insert_stmt, 
            ("user_10", new_time.date(), new_time, "unfollowed_post", "Trap: Unfollowed", "technology")
        )
    print("✅ Trap posts created successfully.")

def test_deliverable_6():
    print("\n" + "="*50)
    print("🧪 Deliverable 6: Prevention of Invalid Posts")
    print("="*50)

    create_trap_posts()
    
    obj = FeedService()
    final_feed = obj.get_personalized_feed("user_1")
    
    final_feed_post_ids = [p.post_id for p in final_feed]
    
    assert "old_post_60h" not in final_feed_post_ids, \
        "❌ Failed: Old post (outside 48h window) infiltrated the feed!"
    print("✅ Success: Old post was correctly filtered out.")
    
    assert "unfollowed_post" not in final_feed_post_ids, \
        "❌ Failed: Unfollowed author's post infiltrated the feed!"
    print("✅ Success: Unfollowed author's post was correctly filtered out.")
    
    print("\n🎉 All tests passed! No invalid posts in the final feed.")

if __name__ == "__main__":
    test_deliverable_6()