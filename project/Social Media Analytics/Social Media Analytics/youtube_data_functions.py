from googleapiclient.discovery import build

# Set up YouTube Data API service
API_KEY = "AIzaSyDzmuulPTNdvu2SEeibzRs2ljf7cCb9tJE"
youtube = build('youtube', 'v3', developerKey=API_KEY)

def get_channel_statistics(channel_id):
    try:
        request = youtube.channels().list(
            part="statistics",
            id=channel_id
        )
        response = request.execute()
        if 'items' in response and response['items']:
            return response['items'][0]['statistics']
        else:
            print("No statistics found for the channel.")
            return {}
    except Exception as e:
        print("An error occurred while fetching channel statistics:", e)
        return {}

def get_video_statistics(video_id):
    try:
        request = youtube.videos().list(
            part="statistics",
            id=video_id
        )
        response = request.execute()
        if 'items' in response and response['items']:
            return response['items'][0]['statistics']
        else:
            print("No statistics found for the video.")
            return {}
    except Exception as e:
        print("An error occurred while fetching video statistics:", e)
        return {}

def get_channel_videos(channel_id, max_results=10):
    try:
        request = youtube.search().list(
            part="id",
            channelId=channel_id,
            maxResults=max_results,
            order="date"
        )
        response = request.execute()
        if 'items' in response and response['items']:
            videos = []
            for item in response['items']:
                if 'videoId' in item['id']:
                    videos.append(item['id']['videoId'])
            return videos
        else:
            print("No videos found for the channel.")
            return []
    except Exception as e:
        print("An error occurred while fetching channel videos:", e)
        return []

def calculate_engagement_rate(video_stats):
    views = int(video_stats.get('viewCount', 0))
    likes = int(video_stats.get('likeCount', 0))
    comments = int(video_stats.get('commentCount', 0))
    favorites = int(video_stats.get('favoriteCount', 0))
    total_engagements = likes + comments + favorites
    engagement_rate = (total_engagements / views) * 100 if views > 0 else 0
    return engagement_rate

def get_video_details(video_id):
    try:
        request = youtube.videos().list(
            part="snippet",
            id=video_id
        )
        response = request.execute()
        if 'items' in response and response['items']:
            return response['items'][0]['snippet']
        else:
            print("No details found for the video.")
            return {}
    except Exception as e:
        print("An error occurred while fetching video details:", e)
        return {}
