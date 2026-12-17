
import asyncio
import random
from pathlib import Path

import edge_tts
from PIL import Image, ImageDraw, ImageFont
from moviepy import ImageClip, AudioFileClip, concatenate_videoclips

WIDTH, HEIGHT = 1080, 1920
OUTPUT = Path("output")
OUTPUT.mkdir(exist_ok=True)

VOICE = "tr-TR-AhmetNeural"

def get_font(size):
    paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "arial.ttf"
    ]
    for path in paths:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()

def make_card(title, subtitle, filename):
    image = Image.new("RGB", (WIDTH, HEIGHT), (18, 20, 43))
    draw = ImageDraw.Draw(image)

    draw.rectangle((0, 0, WIDTH, 24), fill=(255, 190, 40))
    draw.text((65, 100), "BRAWL STARS", font=get_font(65),
              fill=(255, 205, 65))
    draw.text((65, 220), "GÜNDEM", font=get_font(105),
              fill=(255, 255, 255))

    draw.rounded_rectangle(
        (55, 550, 1025, 1370),
        radius=45,
        fill=(35, 40, 75),
        outline=(255, 190, 40),
        width=6
    )

    words = title.split()
    lines, current = [], ""

    for word in words:
        test = (current + " " + word).strip()
        if draw.textbbox((0, 0), test, font=get_font(66))[2] > 850:
            lines.append(current)
            current = word
        else:
            current = test

    if current:
        lines.append(current)

    y = 690
    for line in lines[:7]:
        draw.text((100, y), line, font=get_font(66),
                  fill=(255, 255, 255))
        y += 100

    draw.text((65, 1500), subtitle[:90],
              font=get_font(38), fill=(210, 215, 235))
    draw.text((65, 1780), "BEĞEN • ABONE OL",
              font=get_font(48), fill=(255, 205, 65))

    image.save(filename)

async def create_voice(text, filename):
    communicate = edge_tts.Communicate(text, VOICE)
    await communicate.save(str(filename))

def create_video(script, output_name):
    audio_path = OUTPUT / "voice.mp3"
    asyncio.run(create_voice(script, audio_path))

    audio = AudioFileClip(str(audio_path))

    sections = [
        ("BRAWL STARS HABERLERİ", "GÜNCEL GELİŞMELER"),
        (script[:100], "BRAWL STARS GÜNDEMİ"),
        ("DAHA FAZLASI İÇİN ABONE OL", "YENİ HABERLER YOLDA")
    ]

    clips = []
    duration = audio.duration / len(sections)

    for index, (title, subtitle) in enumerate(sections):
        image_path = OUTPUT / f"card_{index}.png"
        make_card(title, subtitle, image_path)

        clip = ImageClip(str(image_path)).with_duration(duration)
        clips.append(clip)

    video = concatenate_videoclips(clips, method="compose")
    video = video.with_audio(audio)

    video.write_videofile(
        str(OUTPUT / output_name),
        fps=30,
        codec="libx264",
        audio_codec="aac"
    )

    audio.close()
    video.close()

if __name__ == "__main__":
    example = (
        "Brawl Stars gündeminden haberler! "
        "Yeni gelişmeleri kaçırmamak için videoyu beğen "
        "ve kanala abone ol!"
    )
    create_video(example, "test_shorts.mp4")
