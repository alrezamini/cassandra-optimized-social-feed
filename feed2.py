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
            all_posts = []

            feed_posts = []
            for day in [today, yesterday]:
                rows = session.execute(
                    feed_stmt,
                    (user_id, day, last_48_hours)
                )
                feed_posts.append(rows)
            all_posts.append(
                self._merge_two_sorted_lists(
                    feed_posts[0],
                    feed_posts[1],
                    limit,
                )
            )
            

            follows = session.execute(follows_stmt, (user_id,)).all()
            celebrity_ids = [f.author_id for f in follows if f.author_id in CELEBRITY_AUTHORS]
            
            for celeb_id in celebrity_ids:
                celeb_post_by_days = []
                for day in [today, yesterday]:
                    celeb_post_by_days.append(
                        session.execute(
                            celeb_posts_stmt,
                            (celeb_id, day, last_48_hours)
                        )
                    )
                all_posts.append(
                    self._merge_two_sorted_lists(
                        celeb_post_by_days[0],
                        celeb_post_by_days[1],
                        limit,
                    )
                )

            return self.non_recursive_merge(
                all_posts,
                limit=limit
            )

            # return self.recursive_merge(
            #     all_posts[1:],
            #     all_posts[0],
            #     limit,
            # )


    def _merge_two_sorted_lists(self, gen1, gen2, limit):
        gen1_iter = iter(gen1)
        gen2_iter = iter(gen2)

        gen1_next = next(gen1_iter, None)
        gen2_next = next(gen2_iter, None)

        limit_counter = 0
        seen_post_id = set()
        chosen_post = None

        while limit_counter < limit and (gen1_next is not None or gen2_next is not None):
            if gen1_next is None:
                chosen_post = gen2_next
                gen2_next = next(gen2_iter, None)
            elif gen2_next is None:
                chosen_post = gen1_next
                gen1_next = next(gen1_iter, None)
            elif (gen1_next.published_at, gen1_next.post_id) > (gen2_next.published_at, gen2_next.post_id):
                chosen_post = gen1_next
                gen1_next = next(gen1_iter, None)
            else:
                chosen_post = gen2_next
                gen2_next = next(gen2_iter, None)

            if chosen_post.post_id not in seen_post_id:
                seen_post_id.add(chosen_post.post_id)
                yield chosen_post
                limit_counter += 1


    def recursive_merge(self, all_posts, final_merge, limit):
        if not all_posts:
            return final_merge

        final_merge = self._merge_two_sorted_lists(
            final_merge,
            all_posts[0],
            limit,
        )

        return self.recursive_merge(all_posts[1:], final_merge, limit)

    def non_recursive_merge(self, all_posts, limit):
        gen_iter = iter(all_posts)
        final_merge = next(gen_iter, None)
        gen_next = next(gen_iter, None)

        while gen_next:
            final_merge = self._merge_two_sorted_lists(
                final_merge,
                gen_next,
                limit,
            )
            gen_next = next(gen_iter, None)

        return final_merge