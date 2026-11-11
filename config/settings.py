import os

from dotenv import load_dotenv

load_dotenv()

OWNER_ID = int(os.getenv("OWNER_ID", "0"))
EMOJI_REVIEW_CHANNEL_ID = int(os.getenv("EMOJI_REVIEW_CHANNEL_ID", "0"))