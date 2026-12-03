
import os
import asyncio
import subprocess
import random
import math
from PIL import Image, ImageDraw, ImageFont
import edge_tts

W, H = 720, 1280
FPS = 24
DURATION = 18

TOPICS = [
    ("THE FUTURE OF AI", "Artificial intelligence is changing our world. New technology is making things possible that once seemed impossible."),
    ("AMAZING SPACE FACTS", "The universe is full of mysteries. Scientists continue to discover incredible things beyond our planet."),
    ("FUTURE TECHNOLOGY", "Imagine a world with flying cars, smart cities and robots helping people every day.")
]

async def make_voice(text, path):
    tts = edge_tts.Communicate(
        text,
        "en-US-GuyNeural"
    )
    await tts.save(path)

def create_video(title, story, index):
    os.makedirs("videos", exist_ok=True)

    audio = f"videos/voice_{index}.mp3"
    output = f"videos/short_{index}.mp4"

    asyncio.run(make_voice(story, audio))

    font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    font = ImageFont.truetype(font_path, 48)
    small = ImageFont.truetype(font_path, 30)

    command = [
        "ffmpeg", "-y",
        "-f", "rawvideo",
        "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}",
        "-r", str(FPS),
        "-i", "-",
        "-i", audio,
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-shortest",
        "-movflags", "+faststart",
        output
    ]

    process = subprocess.Popen(command, stdin=subprocess.PIPE)

    for frame in range(FPS * DURATION):
        img = Image.new("RGB", (W, H), (12, 18, 45))
        draw = ImageDraw.Draw(img)

        t = frame / FPS

        for j in range(12):
            x = int((j * 83 + t * (35 + j)) % W)
            y = int((j * 137 + t * 45) % H)
            r = 12 + (j % 4) * 8
            draw.ellipse(
                (x-r, y-r, x+r, y+r),
                fill=(30, 75, 130)
            )

        draw.rounded_rectangle(
            (45, 390, 675, 850),
            radius=35,
            fill=(20, 35, 75),
            outline=(70, 150, 255),
            width=4
        )

        bbox = draw.textbbox((0, 0), title, font=font)
        tw = bbox[2] - bbox[0]
        draw.text(
            ((W-tw)//2, 510),
            title,
            font=font,
            fill=(255, 220, 80)
        )

        draw.text(
            (160, 620),
            "WATCH & DISCOVER",
            font=small,
            fill="white"
        )

        draw.text(
            (220, 1120),
            "FOLLOW FOR MORE",
            font=small,
            fill=(100, 200, 255)
        )

        process.stdin.write(img.tobytes())

    process.stdin.close()
    result = process.wait()

    if result != 0:
        raise RuntimeError("Video rendering failed")

    print("Created:", output)

if __name__ == "__main__":
    for i in range(2):
        title, story = TOPICS[i]
        create_video(title, story, i+1)
