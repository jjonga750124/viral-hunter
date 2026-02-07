import os
from googleapiclient.discovery import build
from datetime import datetime, timedelta
import pandas as pd

class ViralFinder:
    def __init__(self, api_key):
        self.youtube = build('youtube', 'v3', developerKey=api_key)

    def search_videos(self, query, max_results=50):
        """
        Searches for videos uploaded in the last 30 days based on the query.
        """
        published_after = (datetime.utcnow() - timedelta(days=30)).isoformat() + 'Z'
        
        try:
            search_response = self.youtube.search().list(
                q=query,
                part='id,snippet',
                maxResults=max_results,
                type='video',
                publishedAfter=published_after,
                order='viewCount' 
            ).execute()

            video_ids = []
            videos = []
            
            for item in search_response.get('items', []):
                video_ids.append(item['id']['videoId'])
                videos.append({
                    'video_id': item['id']['videoId'],
                    'title': item['snippet']['title'],
                    'thumbnail': item['snippet']['thumbnails']['high']['url'],
                    'channel_id': item['snippet']['channelId'],
                    'channel_title': item['snippet']['channelTitle'],
                    'published_at': item['snippet']['publishedAt']
                })

            return self._enrich_video_data(videos, video_ids)

        except Exception as e:
            print(f"An error occurred during search: {e}")
            return []

    def _enrich_video_data(self, videos, video_ids):
        """
        Fetches view counts and channel subscriber counts to calculate viral score.
        """
        if not video_ids:
            return []

        # 1. Get Video Statistics (View Count)
        video_response = self.youtube.videos().list(
            id=','.join(video_ids),
            part='statistics'
        ).execute()

        video_stats = {item['id']: int(item['statistics'].get('viewCount', 0)) for item in video_response['items']}

        # 2. Get Channel Statistics (Subscriber Count)
        channel_ids = list(set(v['channel_id'] for v in videos))
        channel_stats = {}
        
        # Youtube API allows max 50 ids per request. Handling chunks if needed, 
        # but max_results is 50 so one request is usually enough.
        if channel_ids:
             channel_response = self.youtube.channels().list(
                id=','.join(channel_ids[:50]), 
                part='statistics'
            ).execute()
             
             for item in channel_response['items']:
                 # detailed subscriber count might be hidden, check hiddenSubscriberCount
                 if not item['statistics'].get('hiddenSubscriberCount'):
                    channel_stats[item['id']] = int(item['statistics'].get('subscriberCount', 1)) # avoid div by zero
                 else:
                    channel_stats[item['id']] = 0 # Cannot calculate score accurately


        # 3. Calculate Viral Score
        enriched_videos = []
        for video in videos:
            vid = video['video_id']
            cid = video['channel_id']
            
            view_count = video_stats.get(vid, 0)
            subscriber_count = channel_stats.get(cid, 0)
            
            if subscriber_count > 0:
                viral_score = view_count / subscriber_count
            else:
                viral_score = 0 # Penalize if sub count is hidden or 0
            
            video['view_count'] = view_count
            video['subscriber_count'] = subscriber_count
            video['viral_score'] = viral_score
            video['url'] = f"https://www.youtube.com/watch?v={vid}"
            
            enriched_videos.append(video)

        # Sort by Viral Score descending
        enriched_videos.sort(key=lambda x: x['viral_score'], reverse=True)
        
        return enriched_videos
