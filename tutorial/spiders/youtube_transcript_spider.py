import os
from time import sleep
import scrapy
from googleapiclient.discovery import build
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api.proxies import WebshareProxyConfig

from dotenv import load_dotenv
load_dotenv()

PROXY_USERNAME = os.environ.get("PROXY_USERNAME")
PROXY_PASSWORD = os.environ.get("PROXY_PASSWORD")
API_KEY = os.environ.get("YOUTUBE_API_KEY")
CHANNEL_ID = 'UC7tWOTIWzkeJSdz3RAa-feg'  # Replace with your channel ID

ytt_api = YouTubeTranscriptApi(
    proxy_config=WebshareProxyConfig(
        proxy_username=PROXY_USERNAME,
        proxy_password=PROXY_PASSWORD,
    )
)

class YouTubeTranscriptSpider(scrapy.Spider):
    name = 'ytt_channel'
    allowed_domains = ['youtube.com']

    def start_requests(self):
        youtube = build('youtube', 'v3', developerKey=API_KEY)
        video_ids = self.get_all_video_ids(youtube, CHANNEL_ID)
        self.logger.info(f"Found {len(video_ids)} videos.")
        for video_id in video_ids:
            yield scrapy.Request(
                url=f'https://www.youtube.com/watch?v={video_id}',
                callback=self.save_transcript,
                cb_kwargs={'video_id': video_id}
            )

    # ...existing code...

    def save_transcript(self, response, video_id, lang='it'):
        try:
            transcript = ytt_api.fetch(video_id, languages=[lang])
            transcript_text = '\n'.join([entry.text for entry in transcript])
            os.makedirs('transcriptions', exist_ok=True)
            filename = os.path.join('transcriptions', f'youtube_transcript_{video_id}.txt')
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(transcript_text)
            self.logger.info(f"Transcript for {video_id} saved to {filename}")
        except Exception as e:
            self.logger.warning(f"Transcript not available for {video_id}: {e}")
        sleep(2)  # Be polite and avoid hitting rate limits
# ...existing code...