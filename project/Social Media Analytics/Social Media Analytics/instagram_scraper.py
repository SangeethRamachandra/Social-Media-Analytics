# instagram_scraper.py

import instaloader
import pandas as pd
from datetime import datetime
import time
import random
import json
import os
from fake_useragent import UserAgent
from itertools import islice

class AdvancedInstagramScraper:
    def __init__(self):
        self.ua = UserAgent()
        self.proxy_list = self.load_proxies()
        self.current_proxy = None
        self.session_cookies = None
        self.last_request_time = None
        self.request_count = 0

    def load_proxies(self):
        try:
            if os.path.exists('proxies.txt'):
                with open('proxies.txt') as f:
                    return [line.strip() for line in f if line.strip()]
            elif 'INSTA_PROXIES' in os.environ:
                return os.environ['INSTA_PROXIES'].split(',')
            return []
        except Exception:
            return []

    def get_random_user_agent(self):
        return self.ua.random

    def rotate_proxy(self):
        if not self.proxy_list:
            return None
        self.current_proxy = random.choice(self.proxy_list)
        return {
            'http': f'http://{self.current_proxy}',
            'https': f'http://{self.current_proxy}'
        }

    def enforce_rate_limit(self):
        now = datetime.now()
        if self.last_request_time:
            elapsed = (now - self.last_request_time).total_seconds()
            min_delay = 15 + random.random() * 10
            if elapsed < min_delay:
                time.sleep(min_delay - elapsed)
        self.last_request_time = datetime.now()
        self.request_count += 1
        if self.request_count % 10 == 0:
            time.sleep(60 + random.random() * 120)

    def create_instaloader_instance(self):
        user_agent = self.get_random_user_agent()
        L = instaloader.Instaloader(
            sleep=True,
            quiet=True,
            user_agent=user_agent,
            max_connection_attempts=1,
            request_timeout=60
        )
        if self.current_proxy:
            L.context._session.proxies = {
                'http': f'http://{self.current_proxy}',
                'https': f'http://{self.current_proxy}'
            }
        if self.session_cookies:
            L.context._session.cookies.update(self.session_cookies)
        return L

    def login_with_retry(self, L, username, password, max_attempts=3):
        for attempt in range(max_attempts):
            try:
                self.enforce_rate_limit()
                L.login(username, password)
                self.session_cookies = L.context._session.cookies.get_dict()
                return True
            except instaloader.exceptions.BadCredentialsException:
                print("Invalid credentials provided")
                return False
            except instaloader.exceptions.ConnectionException as e:
                print(f"Login attempt {attempt + 1} failed: {str(e)}")
                if attempt == max_attempts - 1:
                    return False
                time.sleep(30 + attempt * 30)
                self.rotate_proxy()
                L = self.create_instaloader_instance()
        return False

    def scrape_profile_safe(self, L, username):
        try:
            self.enforce_rate_limit()
            return instaloader.Profile.from_username(L.context, username)
        except instaloader.exceptions.ProfileNotExistsException:
            print(f"Profile @{username} does not exist.")
            return None
        except instaloader.exceptions.QueryReturnedNotFoundException:
            print(f"Profile @{username} not found (404).")
            return None
        except Exception as e:
            print(f"Error fetching profile: {str(e)}")
            return None

    def scrape_posts_safe(self, profile, max_posts):
        posts_data = []
        try:
            for post in islice(profile.get_posts(), max_posts):
                try:
                    self.enforce_rate_limit()
                    post_data = {
                        'post_id': post.shortcode,
                        'caption': post.caption,
                        'likes': post.likes,
                        'comments': post.comments,
                        'timestamp': post.date_utc.strftime('%Y-%m-%d %H:%M:%S'),
                        'is_video': post.is_video,
                        'video_views': post.video_view_count if post.is_video else 0,
                        'url': f"https://www.instagram.com/p/{post.shortcode}/"
                    }
                    if profile.followers > 0:
                        engagement = ((post.likes + post.comments) / profile.followers) * 100
                        post_data['engagement_rate'] = round(engagement, 2)
                    else:
                        post_data['engagement_rate'] = 0
                    posts_data.append(post_data)
                    time.sleep(5 + random.random() * 10)
                except Exception as e:
                    print(f"Error processing post: {str(e)}")
                    continue
        except Exception as e:
            print(f"Error during post scraping: {str(e)}")
        return posts_data

    def scrape_profile(self, target_username, username=None, password=None, max_posts=5, max_attempts=3):
        for attempt in range(1, max_attempts + 1):
            L = None
            try:
                print(f"\nAttempt {attempt} of {max_attempts}")
                self.rotate_proxy()
                L = self.create_instaloader_instance()
                if username and password:
                    print("Attempting login...")
                    if not self.login_with_retry(L, username, password):
                        continue
                print(f"Fetching profile @{target_username}...")
                profile = self.scrape_profile_safe(L, target_username)
                if not profile:
                    continue
                profile_info = {
                    'username': profile.username,
                    'full_name': profile.full_name,
                    'followers': profile.followers,
                    'following': profile.followees,
                    'bio': profile.biography,
                    'is_private': profile.is_private,
                    'total_posts': profile.mediacount,
                    'profile_pic_url': profile.profile_pic_url,
                    'scraped_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                }
                if profile.is_private:
                    print("Profile is private - cannot fetch posts")
                    profile_info['avg_engagement_rate'] = 0
                    return {
                        'profile_info': profile_info,
                        'recent_posts': []
                    }
                print(f"Fetching up to {max_posts} posts...")
                posts_data = self.scrape_posts_safe(profile, max_posts)
                if posts_data:
                    avg_engagement = sum(p['engagement_rate'] for p in posts_data) / len(posts_data)
                    profile_info['avg_engagement_rate'] = round(avg_engagement, 2)
                else:
                    profile_info['avg_engagement_rate'] = 0
                return {
                    'profile_info': profile_info,
                    'recent_posts': posts_data
                }
            except instaloader.exceptions.QueryReturnedBadRequestException as e:
                print(f"Instagram blocked request: {str(e)}")
                wait_time = min(300 + attempt * 120, 1800)
                print(f"Waiting {wait_time/60:.1f} minutes before retry...")
                time.sleep(wait_time)
                continue
            except Exception as e:
                print(f"Unexpected error: {str(e)}")
                time.sleep(30 + attempt * 30)
                continue
            finally:
                if L:
                    L.close()
        print(f"\nFailed after {max_attempts} attempts")
        return None
