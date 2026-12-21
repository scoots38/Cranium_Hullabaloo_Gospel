import math
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Union


def amplify_m4a(
    input_path: Union[str, Path],
    output_path: Union[str, Path],
    gain_db: float,
) -> Path:
    """Apply gain to an M4A, limiting peaks to help prevent clipping.

    Requires FFmpeg. Positive gain raises the audio level; negative gain lowers it.
    Input and output may be the same path. Existing output files are overwritten
    only after the new audio has been encoded successfully.

    Example:
        amplify_m4a("audio/Intro.m4a", "audio/Intro.m4a", gain_db=6)
    """
    source = Path(input_path).expanduser().resolve()
    output = Path(output_path).expanduser().resolve()

    if not source.is_file():
        raise FileNotFoundError(f"Input audio file does not exist: {source}")
    if source.suffix.lower() != ".m4a" or output.suffix.lower() != ".m4a":
        raise ValueError("Both input and output files must use the .m4a extension.")
    if not output.parent.is_dir():
        raise FileNotFoundError(f"Output directory does not exist: {output.parent}")
    if not math.isfinite(gain_db):
        raise ValueError("gain_db must be a finite number.")

    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg is None:
        raise FileNotFoundError("FFmpeg is required. Install it and ensure it is on PATH.")

    with tempfile.NamedTemporaryFile(
        dir=output.parent,
        suffix=".m4a",
        delete=False,
    ) as temporary_file:
        temporary_output = Path(temporary_file.name)

    gain = f"{gain_db:g}dB"
    command = [
        ffmpeg,
        "-hide_banner",
        "-loglevel",
        "error",
        "-nostdin",
        "-y",
        "-i",
        str(source),
        "-map",
        "0:a:0",
        "-map_metadata",
        "0",
        "-vn",
        "-af",
        f"volume={gain}:precision=double,alimiter=limit=0.98:level=false",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        str(temporary_output),
    ]
    try:
        subprocess.run(command, check=True)
        temporary_output.replace(output)
    finally:
        temporary_output.unlink(missing_ok=True)

    return output
