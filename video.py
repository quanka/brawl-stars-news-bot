
import asyncio
import random
import textwrap
from pathlib import Path

import edge_tts
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from moviepy import (
    ImageClip,
    AudioFileClip,
    CompositeAudioClip,
    concatenate_videoclips
)

W, H = 1080, 1920
OUT = Path("output")
OUT.mkdir(exist_ok=True)

VOICE = "tr-TR-AhmetNeural"

def font(size):
    paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    ]
    for p in paths:
        try:
            return ImageFont.truetype(p, size)
        except OSError:
            pass
    return ImageFont.load_default()

def create_background():
    img = Image.new("RGB", (W, H), (15, 18, 43))
    draw = ImageDraw.Draw(img)

    for y in range(H):
        shade = int(20 + 25 * y / H)
        draw.line((0, y, W, y), fill=(shade // 2, shade // 2, shade))

    return img

def create_scene(title, subtitle, number):
    img = create_background()
    draw = ImageDraw.Draw(img)

    draw.rectangle((0, 0, W, 22), fill=(255, 195, 40))
    draw.text((65, 100), "BRAWL STARS", font=font(65),
              fill=(255, 205, 50))

    draw.rounded_rectangle(
        (50, 420, 1030, 1450),
        radius=45,
        fill=(35, 42, 85),
        outline=(255, 195, 40),
        width=7
    )

    draw.text((90, 500), "SON DAKİKA", font=font(52),
              fill=(255, 205, 50))

    lines = textwrap.wrap(title, width=20)

    y = 680
    for line in lines[:7]:
        draw.text((90, y), line, font=font(75),
                  fill="white", stroke_width=2,
                  stroke_fill=(0, 0, 0))
        y += 110

    draw.text((65, 1550), subtitle[:75], font=font(38),
              fill=(220, 225, 245))

    draw.text((65, 1770), "BEĞEN  +  ABONE OL",
              font=font(55), fill=(255, 205, 50))

    return img

async def make_voice(text, filename):
    communicate = edge_tts.Communicate(
        text,
        voice=VOICE,
        rate="+8%",
        pitch="+3Hz",
        volume="+0%"
    )
    await communicate.save(str(filename))

def make_effect(filename, frequency=650, duration=0.12):
    sample_rate = 44100
    t = np.linspace(0, duration, int(sample_rate * duration))
    envelope = np.exp(-t * 24)
    wave = 0.12 * np.sin(2 * np.pi * frequency * t) * envelope
    from scipy.io.wavfile import write
    write(str(filename), sample_rate, (wave * 32767).astype(np.int16))

def split_script(script):
    sentences = [
        s.strip() for s in script.replace("!", ".").split(".")
        if s.strip()
    ]
    return sentences or [script]

def create_video(script, output_name):
    voice_path = OUT / "voice.mp3"
    asyncio.run(make_voice(script, voice_path))

    audio = AudioFileClip(str(voice_path))
    sentences = split_script(script)

    duration = audio.duration / len(sentences)
    clips = []

    for i, sentence in enumerate(sentences):
        image_path = OUT / f"scene_{i}.png"
        image = create_scene(
            sentence,
            "BRAWL STARS GÜNDEMİ",
            i
        )
        image.save(image_path)

        clip = ImageClip(str(image_path)).with_duration(duration)

        # Hafif yakınlaşma efekti
        clip = clip.resized(
            lambda t: 1 + 0.025 * t / max(duration, 0.1)
        )

        clips.append(clip)

    video = concatenate_videoclips(clips, method="compose")
    video = video.with_audio(audio)

    video.write_videofile(
        str(OUT / output_name),
        fps=30,
        codec="libx264",
        audio_codec="aac",
        preset="medium"
    )

    audio.close()
    video.close()

if __name__ == "__main__":
    example = (
        "Brawl Stars gündeminde yeni gelişmeler var! "
        "Oyuncuların merakla beklediği haberleri sizin için "
        "takip ediyoruz. Yeni haberleri kaçırmamak için "
        "videoyu beğenmeyi ve kanala abone olmayı unutma!"
    )

    create_video(example, "test_shorts.mp4")
