
import os
import json
import asyncio
import random
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import edge_tts

from moviepy.editor import (
    ImageClip,
    AudioFileClip,
    CompositeVideoClip,
    concatenate_videoclips,
    ColorClip
)

W, H = 1080, 1920
FPS = 24
OUTPUT = "output"
os.makedirs(OUTPUT, exist_ok=True)

FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def font(size):
    try:
        return ImageFont.truetype(FONT_PATH, size)
    except:
        return ImageFont.load_default()


def wrap_text(text, fnt, max_width, draw):
    words = str(text).split()
    lines = []
    current = ""

    for word in words:
        test = (current + " " + word).strip()
        if draw.textbbox((0, 0), test, font=fnt)[2] <= max_width:
            current = test
        else:
            if current:
                lines.append(current)
            current = word

    if current:
        lines.append(current)

    return lines


def create_scene(text, scene_number, total):
    # Brawl Stars evreninden esinlenen özgün çizgi film sahnesi
    palettes = [
        ((24, 17, 65), (111, 49, 151)),
        ((15, 52, 84), (35, 132, 150)),
        ((75, 30, 49), (178, 77, 71)),
        ((36, 48, 79), (92, 104, 173)),
        ((61, 34, 85), (155, 87, 166))
    ]

    top, bottom = palettes[scene_number % len(palettes)]

    img = Image.new("RGB", (W, H))
    pixels = img.load()

    for y in range(H):
        t = y / H
        color = tuple(
            int(top[i] * (1 - t) + bottom[i] * t)
            for i in range(3)
        )
        for x in range(W):
            pixels[x, y] = color

    draw = ImageDraw.Draw(img, "RGBA")

    # Arena ışıkları
    random.seed(scene_number + 100)
    for _ in range(45):
        x = random.randint(0, W)
        y = random.randint(0, H)
        r = random.randint(5, 24)
        draw.ellipse(
            (x-r, y-r, x+r, y+r),
            fill=(255, 255, 255, random.randint(15, 55))
        )

    # Üst başlık
    draw.rounded_rectangle(
        (55, 100, W-55, 230),
        radius=35,
        fill=(10, 10, 25, 205),
        outline=(255, 205, 70, 255),
        width=5
    )

    draw.text(
        (90, 140),
        "BRAWL STARS HABER",
        font=font(47),
        fill=(255, 215, 90)
    )

    # Merkezde çizgi film tarzı haber paneli
    draw.rounded_rectangle(
        (65, 520, W-65, 1370),
        radius=55,
        fill=(15, 18, 38, 225),
        outline=(255, 255, 255, 230),
        width=6
    )

    # Dekoratif yıldızlar
    for x, y in [(160, 420), (900, 400), (180, 1480), (900, 1500)]:
        draw.text((x, y), "★", font=font(95), fill=(255, 211, 65))

    fnt = font(61)
    lines = wrap_text(text, fnt, 800, draw)
    lines = lines[:9]

    line_height = 85
    total_height = len(lines) * line_height
    start_y = 945 - total_height // 2

    for i, line in enumerate(lines):
        bbox = draw.textbbox((0, 0), line, font=fnt)
        width = bbox[2] - bbox[0]
        x = (W - width) // 2
        y = start_y + i * line_height

        draw.text(
            (x+3, y+5),
            line,
            font=fnt,
            fill=(0, 0, 0, 200)
        )
        draw.text(
            (x, y),
            line,
            font=fnt,
            fill=(255, 255, 255)
        )

    # Alt bölüm
    draw.rounded_rectangle(
        (100, 1580, W-100, 1730),
        radius=35,
        fill=(255, 190, 45, 255)
    )

    draw.text(
        (W//2, 1655),
        f"SAHNE {scene_number+1}/{total}",
        font=font(45),
        fill=(35, 25, 35),
        anchor="mm"
    )

    return img


async def create_voice(text, path):
    communicate = edge_tts.Communicate(
        text=text,
        voice="tr-TR-AhmetNeural",
        rate="+8%",
        pitch="+2Hz"
    )
    await communicate.save(path)


def animate_image(image, duration, zoom_direction):
    clip = ImageClip(np.array(image)).set_duration(duration)

    if zoom_direction == 0:
        clip = clip.resize(lambda t: 1 + 0.08 * t / duration)
    else:
        clip = clip.resize(lambda t: 1.08 - 0.08 * t / duration)

    clip = clip.set_position("center")
    background = ColorClip(
        size=(W, H),
        color=(10, 10, 20)
    ).set_duration(duration)

    return CompositeVideoClip(
        [background, clip],
        size=(W, H)
    )


def make_video(script, index):
    scenes = script["scenes"]
    clips = []
    voice_files = []

    for i, scene in enumerate(scenes):
        narration = scene["narration"]
        visual = scene["visual"]
        duration = scene.get("duration", 5)

        # Sahne metni ve anlatım
        image = create_scene(
            visual + "\n\n" + narration,
            i,
            len(scenes)
        )

        voice_path = f"{OUTPUT}/voice_{index}_{i}.mp3"
        asyncio.run(create_voice(narration, voice_path))
        voice_files.append(voice_path)

        audio = AudioFileClip(voice_path)
        final_duration = max(duration, audio.duration + 0.3)

        clip = animate_image(
            image,
            final_duration,
            i % 2
        ).set_audio(audio)

        clips.append(clip)

    video = concatenate_videoclips(
        clips,
        method="compose"
    )

    filename = f"{OUTPUT}/brawl_stars_{index+1}.mp4"

    video.write_videofile(
        filename,
        fps=FPS,
        codec="libx264",
        audio_codec="aac",
        preset="ultrafast",
        threads=2
    )

    video.close()

    for clip in clips:
        clip.close()

    for path in voice_files:
        if os.path.exists(path):
            os.remove(path)

    print("Video hazır:", filename)


def main():
    scripts_file = f"{OUTPUT}/scripts.json"

    if not os.path.exists(scripts_file):
        print("scripts.json bulunamadı.")
        return

    with open(scripts_file, "r", encoding="utf-8") as file:
        scripts = json.load(file)

    for index, script in enumerate(scripts[:3]):
        try:
            make_video(script, index)
        except Exception as error:
            print("Video oluşturulamadı:", error)


if __name__ == "__main__":
    main()
