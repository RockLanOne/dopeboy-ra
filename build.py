#!/usr/bin/env python3
"""Build index.html, videos.html and music.html from templates.

Images are referenced as real files under img/ (named with the dopeboy-ra
prefix); nothing is inlined as a data URI.
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "img")

def img_path(name):
    assert os.path.exists(os.path.join(IMG, name)), f"missing image: {name}"
    return f"img/{name}"

def inline_imgs(html):
    return re.sub(r"%%IMG:([^%]+)%%", lambda m: img_path(m.group(1)), html)

def build_index():
    with open(os.path.join(HERE, "template.html")) as f:
        html = f.read()
    html = inline_imgs(html)
    assert "%%" not in html, "unresolved placeholder in index"
    assert "data:image" not in html, "data URI leaked into index"
    with open(os.path.join(HERE, "index.html"), "w") as f:
        f.write(html)
    print("index.html built", len(html))

def build_videos():
    with open(os.path.join(HERE, "videos-template.html")) as f:
        html = f.read()
    vthumb = {}
    for fn in sorted(os.listdir(IMG)):
        m = re.fullmatch(r"dopeboy-ra-vimeo-(\d+)\.jpg", fn)
        if m:
            vthumb[f"vimeo:{m.group(1)}"] = img_path(fn)
    vthumb["vimeo:864196144"] = img_path("dopeboy-ra-sway-vimeo.jpg")
    vthumb["vimeo:864195997"] = img_path("dopeboy-ra-scream-vimeo.jpg")
    assert "/*VTHUMB*/{}" in html
    html = html.replace("/*VTHUMB*/{}", json.dumps(vthumb))
    assert "%%REALESTTHUMB%%" in html
    html = html.replace("%%REALESTTHUMB%%", img_path("dopeboy-ra-vimeo-863451096.jpg"))
    html = inline_imgs(html)
    assert "%%" not in html, "unresolved placeholder in videos"
    assert "data:image" not in html, "data URI leaked into videos"
    # every vimeo id referenced in VIDS must have a thumbnail
    used = set(re.findall(r'"vimeo:(\d+)"', html))
    missing = [i for i in used if f"vimeo:{i}" not in vthumb]
    assert not missing, f"missing thumbnails for vimeo ids: {missing}"
    with open(os.path.join(HERE, "videos.html"), "w") as f:
        f.write(html)
    print("videos.html built", len(html), "vimeo thumbs:", len(vthumb))

def build_music():
    with open(os.path.join(HERE, "music-template.html")) as f:
        html = f.read()
    html = inline_imgs(html)
    assert "%%" not in html, "unresolved placeholder in music"
    assert "data:image" not in html, "data URI leaked into music"
    with open(os.path.join(HERE, "music.html"), "w") as f:
        f.write(html)
    print("music.html built", len(html))

if __name__ == "__main__":
    build_index()
    build_videos()
    build_music()
