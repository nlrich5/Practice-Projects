import yt_dlp

playlist_url = "https://www.youtube.com/playlist?list=PLCGIzmTE4d0g2ZpaT5jiaOXSjt9KixbDw"

ydl_opts = {
    'extract_flat': True,
    'quiet': True,
}

with yt_dlp.YoutubeDL(ydl_opts) as ydl:
    info = ydl.extract_info(playlist_url, download=False)
    
    print(f"Playlist Title: {info.get('title')}\n")
    
    for index, entry in enumerate(info.get('entries', []), start=1):
        title = entry.get('title')
        video_id = entry.get('id')
        video_url = f"https://www.youtube.com/watch?v={video_id}"
        print(f"{index}. {title} ({video_url})")