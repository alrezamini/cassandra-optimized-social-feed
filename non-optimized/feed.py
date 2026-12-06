from datetime import datetime, timedelta
import uuid
import random
import time
from cassandra.concurrent import execute_concurrent_with_args
from db_connect import get_db_session
from config import CELEBRITY_AUTHORS, TOPICS, TOPICS_WEIGHT, TOPIC_SCORE, FRESHNESS_FACTOR
from sql.inserts import (
    INSERT_IN_USER_FEED,
    INSERT_POST,
    SELECT_AUTHOR_FOLLOWERS,
    SELECT_USER_FEED_48H,
    SELECT_USER_FOLLOWS,
    SELECT_POSTS_BY_AUTHOR_48H,
)

class FeedService:

    def get_random_post(self, published_at):
        topic = random.choices(
            TOPICS,
            weights=TOPICS_WEIGHT,
            k=1,
        )[0]
        return {
            'published_at': published_at,
            'topic': topic,
            'day_bucket': published_at.date(),
            'post_id': str(uuid.uuid4()),
        }

    def generate_post(
            self, 
            authors_list,
            authors_same_published,
            same_published_datetime,
            session,
            min_hours,
            max_hours,
        ):

        posts_by_author_data = []
        user_feed_post_data = []

        for author_id in authors_list:

            if author_id in authors_same_published:
                published_at = same_published_datetime
            else:
                hour_range = min_hours + (random.random() * (max_hours - min_hours))
                published_at = datetime.now() - timedelta(hours=hour_range)


            post = self.get_random_post(published_at)
            posts_by_author_data.append(
                (
                    author_id,
                    post['day_bucket'],
                    post['published_at'],
                    post['post_id'],
                    f"Post With {post['topic']} Topic",
                    post['topic']
                )
            )

            if author_id not in CELEBRITY_AUTHORS:
                followers = session.execute(
                    SELECT_AUTHOR_FOLLOWERS,
                    (author_id,)
                ).all()
                for follower in followers:
                    user_feed_post_data.append(
                        (
                            follower.follower_id,
                            post['day_bucket'],
                            post['published_at'],
                            post['post_id'],
                            author_id,
                            f"Post With {post['topic']} Topic",
                            post['topic']
                        )
                    )

        return posts_by_author_data, user_feed_post_data
    

    def publish_posts(self, authors_list, authors_same_published):
            
            with get_db_session() as session:
                post_stmt = session.prepare(INSERT_POST)
                feed_stmt = session.prepare(INSERT_IN_USER_FEED)

                middle_index = len(authors_list) // 2
                same_published_datetime = datetime.now() - timedelta(hours=16)

                posts1 = self.generate_post(
                    authors_list=authors_list[0:middle_index],
                    authors_same_published=authors_same_published,
                    same_published_datetime=same_published_datetime,
                    session=session,
                    min_hours=0,
                    max_hours=15,
                )
                posts2 = self.generate_post(
                    authors_list=authors_list[middle_index:],
                    authors_same_published=authors_same_published,
                    same_published_datetime=same_published_datetime,
                    session=session,
                    min_hours=17,
                    max_hours=48,
                )

                execute_concurrent_with_args(
                    session,
                    post_stmt,
                    posts1[0] + posts2[0],
                    concurrency=10
                )
                execute_concurrent_with_args(
                    session,
                    feed_stmt,
                    posts1[1] + posts2[1],
                    concurrency=10
                )

    def get_feed(self, user_id, limit, ref_time=None):
        if ref_time is None:
            ref_time = datetime.now()
            
        today = ref_time.date()
        yesterday = (ref_time - timedelta(days=1)).date()
        last_48_hours = ref_time - timedelta(hours=48)
        
        with get_db_session() as session:
            feed_stmt = session.prepare(SELECT_USER_FEED_48H)
            follows_stmt = session.prepare(SELECT_USER_FOLLOWS)
            celeb_posts_stmt = session.prepare(SELECT_POSTS_BY_AUTHOR_48H)

            feed_posts = []
            for day in [today, yesterday]:
                rows = session.execute(
                    feed_stmt,
                    (user_id, day, last_48_hours)
                ).all()
                feed_posts.extend(rows)

            follows = session.execute(follows_stmt, (user_id,)).all()
            celebrity_ids = [f.author_id for f in follows if f.author_id in CELEBRITY_AUTHORS]
            
            celebrity_posts = []
            for celeb_id in celebrity_ids:
                for day in [today, yesterday]:
                    rows = session.execute(
                        celeb_posts_stmt,
                        (celeb_id, day, last_48_hours)
                    ).all()
                    celebrity_posts.extend(rows)
            celebrity_posts.sort(
                key=lambda p: (p.published_at, p.post_id),
                reverse=True,
            )

        return self._merge_two_sorted_lists(
            feed_posts,
            celebrity_posts,
            limit
        )


    def _merge_two_sorted_lists(self, list_a, list_b, limit):
        i = 0
        j = 0
        result = []
        seen_ids = set()
        
        while len(result) < limit and (i < len(list_a) or j < len(list_b)):
            
            if i >= len(list_a):
                candidate = list_b[j]
                j += 1
                
            elif j >= len(list_b):
                candidate = list_a[i]
                i += 1
                
            elif (list_a[i].published_at, list_a[i].post_id) > (list_b[j].published_at, list_b[j].post_id):
                candidate = list_a[i]
                i += 1
            else:
                candidate = list_b[j]
                j += 1
            
            if candidate.post_id not in seen_ids:
                seen_ids.add(candidate.post_id)
                result.append(candidate)
        
        return result


    def get_personalized_feed(self, user_id, ref_time=None):
            if ref_time is None:
                ref_time = datetime.now()

            start_candidate = time.perf_counter()
            
            candidates = self.get_feed(user_id, limit=100, ref_time=ref_time)
            
            end_candidate = time.perf_counter()
            candidate_time_ms = (end_candidate - start_candidate) * 1000

            start_ranking = time.perf_counter()
            
            with get_db_session() as session:
                user_row = session.execute(
                    "SELECT interests FROM users WHERE user_id = %s", 
                    (user_id,)
                ).one()
                user_interests = user_row.interests if user_row else set()

                scored_candidates = []
                for post in candidates:
                    topic_score = TOPIC_SCORE if post.topic in user_interests else 0.0
                    
                    age_hours = (ref_time - post.published_at).total_seconds() / 3600
                    freshness_score = (48.0 - age_hours) * FRESHNESS_FACTOR
                    
                    total_score = round(topic_score + freshness_score, 6)
                    
                    scored_candidates.append((total_score, post))

                scored_candidates.sort(
                    key=lambda x: (x[0], x[1].published_at, x[1].post_id), 
                    reverse=True
                )
                
                final_feed = [item[1] for item in scored_candidates[:20]]
                
            end_ranking = time.perf_counter()
            ranking_time_ms = (end_ranking - start_ranking) * 1000


            print(f"⏱️ Candidate Generation Time: {candidate_time_ms:.2f} ms")
            print(f"⏱️ Ranking Time: {ranking_time_ms:.2f} ms")

            return final_feed