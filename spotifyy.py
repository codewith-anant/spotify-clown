import tkinter as tk
from tkinter import filedialog
import pygame
import os

# ─── Setup ───────────────────────────────────────────────────────────────────
pygame.mixer.init()

# ─── Colours (Spotify palette) ────────────────────────────────────────────────
BG        = "#191414"   # main background
SIDEBAR   = "#121212"   # sidebar
GREEN     = "#1DB954"   # spotify green
WHITE     = "#FFFFFF"
GRAY      = "#B3B3B3"
DARK_GRAY = "#282828"
HOVER     = "#1ed760"

# ─── App Window ───────────────────────────────────────────────────────────────
root = tk.Tk()
root.title("Spotify Clone")
root.geometry("900x600")
root.configure(bg=BG)
root.resizable(False, False)

# ─── State ────────────────────────────────────────────────────────────────────
playlist        = []       # list of file paths
current_index   = 0
is_playing      = False
is_paused       = False
volume_level    = 0.7

pygame.mixer.music.set_volume(volume_level)

# ─── Helper ───────────────────────────────────────────────────────────────────
def short_name(path, maxlen=36):
    name = os.path.basename(path)
    name = os.path.splitext(name)[0]
    return name if len(name) <= maxlen else name[:maxlen] + "…"

# ─── Sidebar ──────────────────────────────────────────────────────────────────
sidebar = tk.Frame(root, bg=SIDEBAR, width=220)
sidebar.pack(side="left", fill="y")
sidebar.pack_propagate(False)

tk.Label(sidebar, text="🎵  Spotify", bg=SIDEBAR, fg=GREEN,
         font=("Helvetica", 18, "bold"), pady=20).pack(anchor="w", padx=20)

tk.Label(sidebar, text="YOUR LIBRARY", bg=SIDEBAR, fg=GRAY,
         font=("Helvetica", 9, "bold")).pack(anchor="w", padx=20, pady=(10, 4))

# Playlist listbox
playlist_frame = tk.Frame(sidebar, bg=SIDEBAR)
playlist_frame.pack(fill="both", expand=True, padx=10)

scrollbar = tk.Scrollbar(playlist_frame, bg=DARK_GRAY, troughcolor=SIDEBAR,
                          activebackground=GREEN)
scrollbar.pack(side="right", fill="y")

playlist_box = tk.Listbox(
    playlist_frame,
    bg=SIDEBAR, fg=WHITE,
    selectbackground=DARK_GRAY, selectforeground=GREEN,
    font=("Helvetica", 10),
    bd=0, highlightthickness=0,
    activestyle="none",
    yscrollcommand=scrollbar.set
)
playlist_box.pack(fill="both", expand=True)
scrollbar.config(command=playlist_box.yview)

# ─── Main Area ────────────────────────────────────────────────────────────────
main = tk.Frame(root, bg=BG)
main.pack(side="left", fill="both", expand=True)

# Album art placeholder
art_frame = tk.Frame(main, bg=BG)
art_frame.pack(pady=(40, 10))

album_art = tk.Label(
    art_frame,
    text="♪",
    bg=DARK_GRAY, fg=GREEN,
    font=("Helvetica", 72),
    width=4, height=2,
    relief="flat"
)
album_art.pack()

# Song title & artist
song_var  = tk.StringVar(value="No song selected")
artist_var = tk.StringVar(value="Add songs to get started")

tk.Label(main, textvariable=song_var, bg=BG, fg=WHITE,
         font=("Helvetica", 16, "bold")).pack()
tk.Label(main, textvariable=artist_var, bg=BG, fg=GRAY,
         font=("Helvetica", 11)).pack(pady=(2, 16))

# ─── Progress Bar (canvas) ────────────────────────────────────────────────────
progress_canvas = tk.Canvas(main, bg=BG, height=20, width=500,
                             highlightthickness=0)
progress_canvas.pack()

progress_bg   = progress_canvas.create_rectangle(0, 8, 500, 14,
                                                   fill=DARK_GRAY, outline="")
progress_fill = progress_canvas.create_rectangle(0, 8, 0,   14,
                                                   fill=GREEN,     outline="")
progress_dot  = progress_canvas.create_oval(0, 5, 12, 17,
                                             fill=WHITE, outline="", state="hidden")

time_var = tk.StringVar(value="0:00 / 0:00")
tk.Label(main, textvariable=time_var, bg=BG, fg=GRAY,
         font=("Helvetica", 9)).pack()

# ─── Controls ─────────────────────────────────────────────────────────────────
controls = tk.Frame(main, bg=BG)
controls.pack(pady=12)

btn_cfg = dict(bg=BG, fg=WHITE, font=("Helvetica", 18),
               bd=0, activebackground=BG, activeforeground=GREEN,
               cursor="hand2", relief="flat")

def make_btn(parent, text, cmd, font_size=18, color=WHITE):
    return tk.Button(parent, text=text, command=cmd,
                     bg=BG, fg=color,
                     font=("Helvetica", font_size),
                     bd=0, activebackground=BG, activeforeground=GREEN,
                     cursor="hand2", relief="flat")

btn_prev   = make_btn(controls, "⏮",  lambda: prev_song())
btn_play   = make_btn(controls, "▶",  lambda: toggle_play(), font_size=28, color=GREEN)
btn_next   = make_btn(controls, "⏭",  lambda: next_song())
btn_stop   = make_btn(controls, "⏹",  lambda: stop_song(), font_size=14, color=GRAY)

for b in [btn_prev, btn_play, btn_next, btn_stop]:
    b.pack(side="left", padx=12)

# ─── Volume ───────────────────────────────────────────────────────────────────
vol_frame = tk.Frame(main, bg=BG)
vol_frame.pack(pady=4)

tk.Label(vol_frame, text="🔈", bg=BG, fg=GRAY,
         font=("Helvetica", 12)).pack(side="left", padx=(0, 6))

volume_slider = tk.Scale(
    vol_frame, from_=0, to=100, orient="horizontal",
    bg=BG, fg=WHITE, troughcolor=DARK_GRAY, activebackground=GREEN,
    highlightthickness=0, bd=0, sliderlength=14, length=160,
    showvalue=False, command=lambda v: set_volume(v)
)
volume_slider.set(int(volume_level * 100))
volume_slider.pack(side="left")

tk.Label(vol_frame, text="🔊", bg=BG, fg=GRAY,
         font=("Helvetica", 12)).pack(side="left", padx=(6, 0))

# ─── Bottom Toolbar ───────────────────────────────────────────────────────────
toolbar = tk.Frame(root, bg=DARK_GRAY, height=50)
toolbar.pack(side="bottom", fill="x")
toolbar.pack_propagate(False)

def styled_btn(parent, text, cmd):
    b = tk.Button(parent, text=text, command=cmd,
                  bg=GREEN, fg=WHITE,
                  font=("Helvetica", 10, "bold"),
                  relief="flat", cursor="hand2",
                  padx=14, pady=6,
                  activebackground=HOVER, activeforeground=WHITE)
    return b

styled_btn(toolbar, "+ Add Songs", add_songs_placeholder := None).pack(side="left", padx=12, pady=8)
styled_btn(toolbar, "🗑 Clear All",  lambda: clear_playlist()).pack(side="left", pady=8)

status_var = tk.StringVar(value="Ready")
tk.Label(toolbar, textvariable=status_var, bg=DARK_GRAY, fg=GRAY,
         font=("Helvetica", 9)).pack(side="right", padx=16)

# ─── Music Functions ──────────────────────────────────────────────────────────
def load_song(index):
    global current_index, is_playing, is_paused
    if not playlist:
        return
    current_index = index % len(playlist)
    path = playlist[current_index]
    pygame.mixer.music.load(path)
    pygame.mixer.music.play()
    is_playing = True
    is_paused  = False
    btn_play.config(text="⏸")
    song_var.set(short_name(path))
    artist_var.set("Local File")
    playlist_box.selection_clear(0, "end")
    playlist_box.selection_set(current_index)
    playlist_box.see(current_index)
    status_var.set(f"Playing: {short_name(path)}")

def toggle_play():
    global is_playing, is_paused
    if not playlist:
        add_songs()
        return
    if not is_playing and not is_paused:
        load_song(current_index)
    elif is_playing and not is_paused:
        pygame.mixer.music.pause()
        is_paused = True
        is_playing = False
        btn_play.config(text="▶")
        status_var.set("Paused")
    elif is_paused:
        pygame.mixer.music.unpause()
        is_paused = False
        is_playing = True
        btn_play.config(text="⏸")
        status_var.set(f"Playing: {song_var.get()}")

def stop_song():
    global is_playing, is_paused
    pygame.mixer.music.stop()
    is_playing = False
    is_paused  = False
    btn_play.config(text="▶")
    progress_canvas.coords(progress_fill, 0, 8, 0, 14)
    progress_canvas.coords(progress_dot,  0, 5, 12, 17)
    time_var.set("0:00 / 0:00")
    status_var.set("Stopped")

def next_song():
    if playlist:
        load_song((current_index + 1) % len(playlist))

def prev_song():
    if playlist:
        load_song((current_index - 1) % len(playlist))

def set_volume(val):
    global volume_level
    volume_level = int(val) / 100
    pygame.mixer.music.set_volume(volume_level)

def add_songs():
    files = filedialog.askopenfilenames(
        title="Select Music Files",
        filetypes=[("Audio Files", "*.mp3 *.wav *.ogg *.flac"), ("All Files", "*.*")]
    )
    for f in files:
        if f not in playlist:
            playlist.append(f)
            playlist_box.insert("end", short_name(f))
    if playlist and not is_playing and not is_paused:
        load_song(0)
    status_var.set(f"{len(playlist)} song(s) in library")

def clear_playlist():
    global playlist, current_index, is_playing, is_paused
    stop_song()
    playlist.clear()
    playlist_box.delete(0, "end")
    current_index = 0
    song_var.set("No song selected")
    artist_var.set("Add songs to get started")
    status_var.set("Playlist cleared")

# Fix the Add Songs button now that function is defined
toolbar.winfo_children()[0].config(command=add_songs)

# Double-click playlist item to play
playlist_box.bind("<Double-Button-1>", lambda e: load_song(playlist_box.curselection()[0])
                  if playlist_box.curselection() else None)

# ─── Progress Updater ─────────────────────────────────────────────────────────
def update_progress():
    if is_playing and pygame.mixer.music.get_busy():
        pos_ms  = pygame.mixer.music.get_pos()
        pos_sec = pos_ms // 1000
        mins, secs = divmod(pos_sec, 60)

        # Approximate total (pygame doesn't give duration easily)
        total_sec = 240  # default 4 min estimate
        fraction  = min(pos_sec / total_sec, 1.0)
        fill_x    = int(fraction * 500)

        progress_canvas.coords(progress_fill, 0, 8, fill_x, 14)
        progress_canvas.coords(progress_dot, fill_x - 6, 5, fill_x + 6, 17)
        progress_canvas.itemconfig(progress_dot, state="normal")
        time_var.set(f"{mins}:{secs:02d} / ~4:00")
    elif is_playing and not pygame.mixer.music.get_busy():
        # Song ended — auto next
        next_song()

    root.after(500, update_progress)

update_progress()

# ─── Run ──────────────────────────────────────────────────────────────────────
root.mainloop()