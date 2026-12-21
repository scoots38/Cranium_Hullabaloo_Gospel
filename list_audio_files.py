from pathlib import Path
from adjust_m4a_volume import amplify_m4a


AUDIO_EXTENSIONS = {
    ".3gp",
    ".aac",
    ".aif",
    ".aiff",
    ".alac",
    ".amr",
    ".ape",
    ".au",
    ".flac",
    ".m4a",
    ".m4b",
    ".m4p",
    ".mid",
    ".midi",
    ".mka",
    ".mp2",
    ".mp3",
    ".mpc",
    ".oga",
    ".ogg",
    ".opus",
    ".wav",
    ".wma",
    ".wv",
}


def find_audio_files(root: Path) -> tuple[list[Path], list[Path]]:
    voice_recordings = []
    other_audio_files = []

    for path in root.rglob("*"):
        if not path.is_file() or ".git" in path.relative_to(root).parts:
            continue

        extension = path.suffix.casefold()
        if extension not in AUDIO_EXTENSIONS:
            continue

        absolute_path = path.resolve()
        if extension == ".m4a":
            voice_recordings.append(absolute_path)
        else:
            other_audio_files.append(absolute_path)

    sort_paths = lambda paths: sorted(paths, key=lambda path: str(path).casefold())
    return sort_paths(voice_recordings), sort_paths(other_audio_files)


def print_paths(title: str, paths: list[Path]) -> None:
    print(f"{title} ({len(paths)}):")
    if paths:
        for path in paths:
            print(path)
    else:
        print("(none)")


def main() -> None:
    repository_root = Path(__file__).resolve().parent
    voice_recordings, other_audio_files = find_audio_files(repository_root)

    print_paths(".m4a voice recordings", voice_recordings)
    print()
    print_paths("Other audio files", other_audio_files)


if __name__ == "__main__":
    repository_root = Path(__file__).resolve().parent
    voice_recordings, other_audio_files = find_audio_files(repository_root)
    if not voice_recordings:
        raise FileNotFoundError("No .m4a voice recordings were found.")

    for voice_recording in voice_recordings:
        amplify_m4a(
            input_path=voice_recording,
            output_path=voice_recording,
            gain_db=12.0,
        )
