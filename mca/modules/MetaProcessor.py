from pathlib import Path
from pprint import pprint

import mutagen
from dotenv import dotenv_values

from mca.core.db_butler import *
from mca_tools.cacher import get_session
from mca_tools.utils import api_request_handler
import requests

CONFIG_CONSTANTS = dotenv_values(Path("config",".env"))
mb_header = {"User-Agent": f"{CONFIG_CONSTANTS["APP_NAME"]}/{CONFIG_CONSTANTS["VERSION"]} ( {CONFIG_CONSTANTS["CONTACT_EMAIL"]} )"}
logger = set_logger(__name__)
musicbrainz_session = get_session("musicbrainz")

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
			is_identify_mbid = False
			is_identify_artist_title = False
			is_identify_file_name = False
			is_identify_acoustic_id = False
			is_unidentifiable = False
			is_identify_isrc = False
			#identify
			if cassette.mbid:
				try:
					api=f"https://musicbrainz.org/ws/2/recording/{cassette.mbid}?fmt=json"
					api_request_handler(api, musicbrainz_session, mb_header)
					is_identify_mbid = True
				except requests.exceptions.HTTPError as e:
					if e.response.status_code == 400:
						logger.warning(f"{path} embedded MBID is invalid")
					else:
						logger.error(f"Something went wrong with MBID API-validation | {path}")
			if not is_identify_mbid and (cassette.artist and cassette.title):
				if get_mbid_from_artist_and_title(Artists,cassette.artist,cassette.title):
					is_identify_artist_title = True
				else:
					api=f"https://musicbrainz.org/ws/2/recording/?query=artist:"{cassette.artist}"ANDrecording="{cassette.title}"&fmt=json"
					arttite = api_request_handler(api, musicbrainz_session, mb_header)
					#API TBD
			elif not is_identify_artist_title and cassette.isrc:
				pass
			elif not is_identify_isrc and cassette.file_name:
				pass
			else:
				pass
				#Acoustic id






class Cassette:
	def __init__(self, file_path : Path ) -> None:
		self.file_path = file_path
		self.file_name = file_path.stem
	def extract_metadata(self):
		file =  mutagen.File(self.file_path)
		tags = {key:val for key , val in file.tags}
		info = vars(file.info)
		pprint(tags)
		pprint(info)
		# print(self.file_name)
		self.mbid = tags.get("mbid", None)
		self.artist = tags.get("artist",None)
		self.title = tags.get("title",None)
		self.isrc = tags.get("isrc",None)





Cassette(Path("/home/vinish/Downloads/08 - Coming Up Roses.flac")).extract_metadata()
