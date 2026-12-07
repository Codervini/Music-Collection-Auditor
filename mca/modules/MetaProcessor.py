from pprint import pprint

import mutagen
from pathlib import Path

MUSIC_EXTENSIONS = [
    # Lossless audio
    ".flac", ".alac", ".wav", ".aiff", ".aif",
    ".ape", ".wv", ".tta", ".tak", ".dsf", ".dff",

    # Lossy audio
    ".mp3", ".aac", ".m4a", ".ogg", ".opus",
    ".wma", ".mp2", ".mpc", ".spx", ".ra", ".rm",

    # Uncompressed / raw audio
    ".pcm", ".raw", ".au", ".snd",

    # MIDI / tracker music
    ".mid", ".midi", ".kar", ".mod", ".xm",
    ".it", ".s3m", ".mt2",

    # Other music formats
    ".amr", ".3ga", ".ac3", ".dts", ".mka",
    ".caf", ".webm"
]

class MetaProcessor:
	def __init__(self, folder_path: Path) -> None:
		self.folder_path = folder_path
		self.file_paths = self._recursive_file_list()
	def _recursive_file_list(self) -> list[Path]:
		return [p for p in self.folder_path.rglob("*") if p.is_file() and p.suffix.lower() in MUSIC_EXTENSIONS]
	def print_file_paths(self):
		for i in self.file_paths:
			print(str(i))
	def run(self):
		for path in self.file_paths:
			cassette = Cassette(path)

			#identify



class Cassette:
	def __init__(self, file_path : Path ) -> None:
		self.file_path = file_path
	def extract_metadata(self):
		file =  mutagen.File(self.file_path)
		pprint(file.tags)
		pprint(vars(file.info))



Cassette(Path("/home/vinish/Downloads/08 - Coming Up Roses.flac")).extract_metadata()
