
from __future__ import annotations

import numpy as np
import matplotlib.pyplot as plt
import sounddevice as sd

from pydub import AudioSegment
from pathlib import Path


def mp4_to_mp3_pydub(mp4_path: str, mp3_path: str, bitrate: str = "192k") -> None:
    """Extracts audio from an MP4 and exports it as an MP3 using pydub."""
    audio = AudioSegment.from_file(mp4_path, format="mp4")
    audio.export(mp3_path, format="mp3", bitrate=bitrate)

def interactive_crop(input_path, save_path):

    # --------------------------------------------------
    # LOAD AUDIO
    # --------------------------------------------------

    audio = AudioSegment.from_file(input_path)

    # Convert to numpy array for efficient playback
    samples = np.array(audio.get_array_of_samples())

    # Handle stereo audio
    if audio.channels == 2:
        samples = samples.reshape(-1, 2)

    # Normalize audio for sounddevice
    samples = samples.astype(np.float32) / (2 ** (8 * audio.sample_width - 1))

    sr = audio.frame_rate
    duration = len(audio) / 1000

    print(f"Loaded audio: {duration:.2f} seconds")
    print(f"Sample rate: {sr} Hz")

    # --------------------------------------------------
    # STATE
    # --------------------------------------------------

    start = 0.0
    end = 10.0
    cursor = 0.0

    # --------------------------------------------------
    # WAVEFORM
    # --------------------------------------------------

    # Downsample ONLY for plotting (not audio playback)
    plot_step = max(1, sr // 100)

    mono = samples.mean(axis=1) if samples.ndim == 2 else samples

    plot_samples = mono[::plot_step]
    plot_times = np.arange(len(plot_samples)) * plot_step / sr

    fig, ax = plt.subplots(figsize=(14, 5))
    plt.subplots_adjust(bottom=0.22)

    ax.plot(plot_times, plot_samples, linewidth=0.4)
    ax.set_xlim(0, duration)
    ax.set_xlabel("Time (seconds)")
    ax.set_ylabel("Amplitude")
    ax.set_title("Interactive Audio Cropper")

    start_line = ax.axvline(start, color="green", linewidth=2,
                            label="Start")
    end_line = ax.axvline(end, color="red", linewidth=2,
                          label="End")
    cursor_line = ax.axvline(cursor, color="blue", linestyle="--",
                             label="Cursor")

    ax.legend(loc="upper right")

    # --------------------------------------------------
    # DISPLAY STATUS
    # --------------------------------------------------

    status = fig.text(
        0.5, 0.04, "",
        ha="center",
        fontsize=11
    )

    def update():

        start_line.set_xdata([start, start])
        end_line.set_xdata([end, end])
        cursor_line.set_xdata([cursor, cursor])

        length = end - start

        status.set_text(
            f"Start: {start:.3f}s | End: {end:.3f}s | "
            f"Length: {length:.3f}s | Cursor: {cursor:.3f}s"
        )

        fig.canvas.draw_idle()

    # --------------------------------------------------
    # AUDIO PREVIEW
    # --------------------------------------------------

    def preview():

        i0 = int(start * sr)
        i1 = int(end * sr)

        clip = samples[i0:i1]

        if len(clip) == 0:
            return

        sd.stop()
        sd.play(clip, sr)

    # --------------------------------------------------
    # KEYBOARD CONTROLS
    # --------------------------------------------------

    def on_key(event):

        nonlocal start, end, cursor

        key = event.key

        # Move cursor
        if key == "left":
            cursor = max(0, cursor - 0.1)

        elif key == "right":
            cursor = min(duration, cursor + 0.1)

        elif key == "shift+left":
            cursor = max(0, cursor - 1.0)

        elif key == "shift+right":
            cursor = min(duration, cursor + 1.0)

        # Set boundaries at cursor
        elif key == "b":
            start = cursor
            end = max(end, start)

        elif key == "e":
            end = cursor
            start = min(start, end)

        # Preview selected audio
        elif key == " ":
            preview()

        # Stop audio
        elif key == "escape":
            sd.stop()

        # Save
        elif key == "enter":

            if end <= start:
                print("Invalid crop: end must be after start.")
                return

            clip = audio[int(start * 1000):int(end * 1000)]

            clip.export(save_path, format="mp3")

            print(f"Saved: {save_path}")
            sd.stop()
            plt.close(fig)
            return

        # Quit without saving
        elif key == "q":
            sd.stop()
            plt.close(fig)
            return

        update()

    # --------------------------------------------------
    # MOUSE CONTROLS
    # --------------------------------------------------

    def on_click(event):

        nonlocal cursor

        if event.inaxes != ax:
            return

        cursor = np.clip(event.xdata, 0, duration)
        update()

    fig.canvas.mpl_connect("key_press_event", on_key)
    fig.canvas.mpl_connect("button_press_event", on_click)

    # --------------------------------------------------
    # INITIALIZE
    # --------------------------------------------------

    update()

    print("""
CONTROLS
--------
Click waveform    : Move cursor
Left / Right     : Move cursor 0.1 seconds
Shift + Left     : Move cursor 1 second backward
Shift + Right    : Move cursor 1 second forward
B                : Set START at cursor
E                : Set END at cursor
Space            : Preview selected snippet
Escape           : Stop playback
Enter            : SAVE snippet
Q                : Quit without saving
""")

    plt.show()


from pydub import AudioSegment
from pathlib import Path


def stitch_mp3s(input_paths, save_path):
    """
    Concatenate multiple MP3 files in the supplied order.

    Parameters
    ----------
    input_paths : list
        List of paths to MP3 files, in the desired order.

    save_path : str
        Path where the combined MP3 will be saved.
    """

    if not input_paths:
        raise ValueError("input_paths cannot be empty.")

    combined = AudioSegment.empty()

    for i, path in enumerate(input_paths):

        if not Path(path).is_file():
            raise FileNotFoundError(f"File not found: {path}")

        print(f"Loading {i + 1}/{len(input_paths)}: {path}")

        audio = AudioSegment.from_mp3(path)

        combined += audio

    # Export combined audio
    combined.export(save_path, format="mp3")

    print(f"\nSuccessfully saved combined audio:")
    print(save_path)
    print(f"Total duration: {len(combined) / 1000:.2f} seconds")



from pydub import AudioSegment
from pathlib import Path


def m4a_to_mp3(input_path, save_path):
    """
    Convert an M4A audio file to MP3.

    Parameters
    ----------
    input_path : str
        Path to the input M4A file.

    save_path : str
        Path where the output MP3 will be saved.
    """

    if not Path(input_path).is_file():
        raise FileNotFoundError(f"File not found: {input_path}")

    audio = AudioSegment.from_file(input_path, format="m4a")

    audio.export(
        save_path,
        format="mp3",
        bitrate="192k"
    )

    print(f"Successfully converted to MP3: {save_path}")
    print(f"Duration: {len(audio) / 1000:.2f} seconds")

from pathlib import Path
from pydub import AudioSegment


def mov_to_mp3(
    mov_path: str | Path,
    mp3_path: str | Path | None = None,
    bitrate: str = "192k",
) -> Path:
  """Extract the audio track from a .mov file and save it as an .mp3."""
  src = Path(mov_path).expanduser().resolve()
  if not src.is_file():
    raise FileNotFoundError(f"Input file not found: {src}")

  dst = (
      Path(mp3_path).expanduser().resolve()
      if mp3_path is not None
      else src.with_suffix(".mp3")
  )
  dst.parent.mkdir(parents=True, exist_ok=True)

  audio = AudioSegment.from_file(src, format="mov")
  audio.export(dst, format="mp3", bitrate=bitrate)
  return dst



if __name__ == "__main__":

    # input_path =  "/Users/scott/Downloads/jairus.mp3"
    # save_path = "/Users/scott/Documents/Gospel_Hullaballoo/Cranium_Hullabaloo_Gospel/audio/scripture_stories/jesus_raises_jairus_daughter/jairus_2.mp3"

    # interactive_crop(input_path, save_path)
    # to_combine = ["/Users/scott/Documents/Gospel_Hullaballoo/Cranium_Hullabaloo_Gospel/audio/scripture_stories/jesus_raises_jairus_daughter/jairus_1.mp3",
    #                "/Users/scott/Documents/Gospel_Hullaballoo/Cranium_Hullabaloo_Gospel/audio/scripture_stories/jesus_raises_jairus_daughter/jairus_2.mp3"]
    # save_path = "/Users/scott/Documents/Gospel_Hullaballoo/Cranium_Hullabaloo_Gospel/audio/scripture_stories/jesus_raises_jairus_daughter/jairus_combined.mp3"
    # stitch_mp3s(to_combine, save_path)

    # mp4_path = "/Users/scott/Downloads/the-sons-of-helaman-go-forward-in-faith-eng-360p.mp4"
    # mp3_paths = [
    #     '/Users/scott/Downloads/We Thank Thee, O God, for a Prophet Accompaniment.mp3',
    #     '/Users/scott/Downloads/High on the Mountain Top Accompaniment.mp3',
    #     '/Users/scott/Downloads/Standing on the Promises Accompaniment.mp3',
    #     '/Users/scott/Downloads/I Will Walk with Jesus Accompaniment.mp3',
    #     '/Users/scott/Downloads/Go Tell It on the Mountain Accompaniment.mp3',
    #     '/Users/scott/Downloads/Fun to Do Accompaniment.mp3',
    #     '/Users/scott/Downloads/The Golden Plates Accompaniment.mp3',
    #     '/Users/scott/Downloads/The Priesthood Is Restored Accompaniment.mp3'
    # ]
    # # mp4_to_mp3_pydub(mp4_path, mp3_path)
    # output_paths = [
    #     '/Users/scott/Documents/Gospel_Hullaballoo/Cranium_Hullabaloo_Gospel/audio/background_music/we_thank_thee_o_god_for_a_prophet.mp3',
    #     '/Users/scott/Documents/Gospel_Hullaballoo/Cranium_Hullabaloo_Gospel/audio/background_music/high_on_the_mountain_top.mp3',
    #     '/Users/scott/Documents/Gospel_Hullaballoo/Cranium_Hullabaloo_Gospel/audio/background_music/standing_on_the_promises.mp3',
    #     '/Users/scott/Documents/Gospel_Hullaballoo/Cranium_Hullabaloo_Gospel/audio/background_music/i_will_walk_with_jesus.mp3',
    #     '/Users/scott/Documents/Gospel_Hullaballoo/Cranium_Hullabaloo_Gospel/audio/background_music/go_tell_it_on_the_mountain.mp3',
    #     '/Users/scott/Documents/Gospel_Hullaballoo/Cranium_Hullabaloo_Gospel/audio/background_music/fun_to_do.mp3',
    #     '/Users/scott/Documents/Gospel_Hullaballoo/Cranium_Hullabaloo_Gospel/audio/background_music/the_golden_plates.mp3',
    #     '/Users/scott/Documents/Gospel_Hullaballoo/Cranium_Hullabaloo_Gospel/audio/background_music/the_priesthood_is_restored.mp3'
    # ]
    # import shutil
    # for input_path, output_path in zip(mp3_paths, output_paths):
    #     shutil.copy(input_path, output_path)
    #     print(f"Copied {input_path} to {output_path}")
    
    # mp4_to_mp3_pydub(input_path, output_path)

    interactive_crop('/Users/scott/Downloads/britta.mp3', '/Users/scott/Documents/Gospel_Hullaballoo/Cranium_Hullabaloo_Gospel/audio/family_members/britta/britta.mp3')
    # interactive_crop('/Users/scott/Downloads/andy.mp3', '/Users/scott/Documents/Gospel_Hullaballoo/Cranium_Hullabaloo_Gospel/audio/family_members/andy/andy.mp3')
    # interactive_crop('/Users/scott/Downloads/daniel.mp3', '/Users/scott/Documents/Gospel_Hullaballoo/Cranium_Hullabaloo_Gospel/audio/family_members/daniel/daniel.mp3')

    # input_path = '/Users/scott/Downloads/We Are All Enlisted Accompaniment.mp3'
    # output_path = '/Users/scott/Documents/Gospel_Hullaballoo/Cranium_Hullabaloo_Gospel/audio/Outro music.mp3'
    # interactive_crop(input_path, output_path)

    # input_path = "/Users/scott/Documents/Gospel_Hullaballoo/Cranium_Hullabaloo_Gospel/audio/temples/raleigh/fun_fact.m4a"
    # save_path = "/Users/scott/Documents/Gospel_Hullaballoo/Cranium_Hullabaloo_Gospel/audio/temples/raleigh/fun_fact.mp3"
    # m4a_to_mp3(input_path, save_path)

    # mp4_to_mp3_pydub("/Users/scott/Downloads/2025-09-jesus-heals-a-woman-and-raises-jairuss-daughter-eng-360p.mp4", "/Users/scott/Downloads/jairus.mp3")
