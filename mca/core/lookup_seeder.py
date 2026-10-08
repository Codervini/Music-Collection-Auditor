from pathlib import Path
from pprint import pprint

from babel.core import Locale, UnknownLocaleError
from babel.localedata import locale_identifiers
from dotenv import dotenv_values

from mca.core.db_butler import fetch_id_by_value, insert_multiple_columns_data
from mca.core.logger import set_logger
from mca_tools.cacher.api_cacher import get_session
from mca_tools.utils import api_request_handler
from schema.lookup.file_universe_lookup import *

CONFIG_CONSTANTS = dotenv_values(Path("config",".env"))
logger = set_logger(__name__)
lastfm_api_key = CONFIG_CONSTANTS["LASTFM_API_KEY"]
restcountries_session = get_session("restcountries",60)


def seed_country_lookup_restcountries():
    # 254 Countries
    offset = [0,100,200]
    limit = [100,100,54]
    for i in range(0, len(offset)):
        api = f"https://api.restcountries.com/countries/v5?limit={limit[i]}&offset={offset[i]}&response_fields=names,codes,region,subregion,continents&response_fields_omit=names.translations"
        data = api_request_handler(api,restcountries_session,{'Authorization': f'Bearer {CONFIG_CONSTANTS["REST_COUNTRIES_API_KEY"]}'})
        for i in range(0,data["data"]["meta"]["count"]):
            columns_data =  {"name":data["data"]["objects"][i]["names"]["common"],
                            "official_name": data["data"]["objects"][i]["names"]["official"],
                            "alpha2":data["data"]["objects"][i]["codes"]["alpha_2"],
                            "alpha3": data["data"]["objects"][i]["codes"]["alpha_3"],
                            "numeric_code":data["data"]["objects"][i]["codes"]["ccn3"],
                            "continent":", ".join(data["data"]["objects"][i]["continents"])
                            }
            insert_multiple_columns_data(CountryLookup,columns_data)
    logger.info(" Country Lookup Seeded")

def seed_gender_lookup():
    genders = [
    ("Male",                "Identifies as male"),
    ("Female",              "Identifies as female"),
    ("Trans Male",          "Identifies as trans male"),
    ("Trans Female",        "Identifies as trans female"),
    ("Non-binary",          "Identifies outside the male/female binary"),
    ("Genderqueer",         "Identifies as genderqueer or gender non-conforming"),
    ("Genderfluid",         "Gender identity that shifts over time"),
    ("Agender",             "Identifies as having no gender"),
    ("Bigender",            "Identifies as two genders"),
    ("Androgyne",           "Identifies as androgynous or between genders"),
    ("Two-Spirit",          "Indigenous North American third-gender identity"),
    ("Intersex",            "Born with variations in sex characteristics"),
    ("Boy Group",           "All-male musical group"),
    ("Girl Group",          "All-female musical group"),
    ("Mixed Group",         "Mixed-gender musical group"),
    ("Trans Male Group",    "Group identifying as trans male"),
    ("Trans Female Group",  "Group identifying as trans female"),
    ("Mixed Trans Group",   "Group with mixed trans gender identities"),
    ("Not Applicable",      "Entity for which gender is not applicable"),
    ("Unknown",             "Gender not known or not recorded"),
    ("Prefer Not to Say",   "Gender withheld by choice"),
    ]
    for i in genders:
        insert_multiple_columns_data(GenderLookup,{"name":i[0],"description":i[1]})
    logger.info(" Gender Lookup Seeded")

def seed_artist_type_lookup():
    artist_types = [
        ("Person","A single individual artist","b6e035f4-3ce9-331c-97df-83397230b0df","MusicBrainz"),
        ("Group","A band, ensemble, or musical group","e431f5f6-b5d2-343d-8b36-72607fffb74b","MusicBrainz"),
        ("Choir","A vocal ensemble or chorus","6124967d-7e3a-3eba-b642-c9a2ffb44d94","MusicBrainz"),
        ("Orchestra","A large classical or symphonic ensemble","a0b36c92-3eb1-3839-a4f9-4799823f54a5","MusicBrainz"),
        ("Character","A fictional or animated character","5c1375b0-f18d-3db7-a164-a49d7a63773f","MusicBrainz"),
        ("Other","An artist type that does not fit standard categories","ac897045-5043-3294-969b-187360e45d86","MusicBrainz"),
        ("Unknown","Artist type not known or not recorded",None,"Codervini"),
    ]
    for i in artist_types:
        insert_multiple_columns_data(ArtistTypeLookup,{"name":i[0],"description":i[1],"alt_type_id":i[2],"ingestion_source":i[3]})
    logger.info(" Artist Type Lookup Seeded")

def seed_alias_types_lookup():
    alias_types = [
    ("Artist Name",       "An alternative name the artist performs or is known under"),
    ("Legal Name",        "The official birth or legal name, e.g. Stefani Germanotta → Lady Gaga"),
    ("Search Hint",       "A misspelling or common variation to aid search, e.g. Led Zepplin"),
    ("Stage Name",        "A performance name adopted for public use, distinct from legal name"),
    ("Nickname",          "An informal name given by fans, peers or media, e.g. The Boss, The King"),
    ("Alter Ego",         "A distinct persona adopted for a specific creative project, e.g. Ziggy Stardust"),
    ("Abbreviation",      "A shortened form of the artist name, e.g. JT for Justin Timberlake"),
    ("Transliteration",   "A phonetic rendering into another script, e.g. Чайковский → Tchaikovsky"),
    ("Translation",       "A meaning-based rendering into another language"),
    ("Contractual Alias", "A name used to bypass label or contractual restrictions"),
    ("Collaboration Name","A name used specifically for a joint project or group effort"),
    ("Birth Name",        "The name given at birth, before any legal or stage name change"),
    ("Collective Name",   "A shared name used by a group or rotating set of artists as one identity"),
    ("Unspecified",       "Alias type not yet determined — assign a specific type after research"),
    ]
    for i in alias_types:
            insert_multiple_columns_data(AliasTypeLookup,{"name":i[0],"description":i[1]})
    logger.info(" Alias Type Lookup Seeded")


def seed_locale_lookup():
    rtl_scripts = {"Arab", "Hebr", "Thaa", "Tfng", "Syrc", "Nkoo", "Adlm"}
    for locale_str in locale_identifiers():
        try:
            loc = Locale.parse(locale_str, sep="_")
            script  = str(loc.script)    if loc.script    else None
            region  = str(loc.territory) if loc.territory else None
            insert_multiple_columns_data(LocaleLookup,{
                "code":          locale_str,
                "language_code": str(loc.language),
                "region_code":   region,
                "script_code":   script,
                "display_name":  loc.get_display_name("en"),
                "is_rtl":        script in rtl_scripts if script else False,
            })
        except UnknownLocaleError:
            continue
    logger.info(" Locale Lookup Seeded")

def seed_link_types_lookup():
    link_types = [

    # Official
    ("Official Homepage","https://","Artist's official website","fe33d22f-c3b0-4d68-bd53-a856badf2b15","MusicBrainz"),
    ("Official Store","https://","Official merch or music store",None,"Codervini"),

    # Social Networks
    ("Facebook","https://www.facebook.com/","Facebook page or profile",None,"Codervini"),
    ("Instagram","https://www.instagram.com/","Instagram profile", None,"Codervini"),
    ("Twitter","https://twitter.com/","Twitter/X profile",None,"Codervini"),
    ("TikTok","https://www.tiktok.com/@","TikTok profile",None,"Codervini"),
    ("Myspace","https://myspace.com/","Myspace page","bac47923-ecde-4b59-822e-d08f0cd10156","MusicBrainz"),
    ("SoundCloud","https://soundcloud.com/","SoundCloud profile","89e4a949-0976-440d-bda1-5f772c1e5710","MusicBrainz"),
    ("Snapchat","https://www.snapchat.com/add/","Snapchat profile",None,"Codervini"),
    ("Threads","https://www.threads.net/@","Threads profile",None,"Codervini"),
    ("Bluesky","https://bsky.app/profile/","Bluesky profile",None,"Codervini"),
    ("Mastodon","https://","Mastodon profile",None,"Codervini"),
    ("Tumblr","https://","Tumblr blog",None,"Codervini"),

    # Video
    ("YouTube","https://www.youtube.com/","Official YouTube channel","6a540e5b-58c6-4192-b6ba-dbc71ec8fcf0","MusicBrainz"),
    ("YouTube Music","https://music.youtube.com/","YouTube Music channel","631712a0-7525-42ba-b7a3-605aa7a238c4","MusicBrainz"),
    ("Vimeo","https://vimeo.com/","Vimeo channel",None,"Codervini"),

    # Streaming
    ("Spotify","https://open.spotify.com/artist/","Spotify artist page",None,"Codervini"),
    ("Apple Music","https://music.apple.com/","Apple Music artist page","64785d6c-2eeb-4f86-9418-b6c2d6c53c13","MusicBrainz"),
    ("Tidal","https://tidal.com/browse/artist/","Tidal artist page", None,"Codervini"),
    ("Deezer","https://www.deezer.com/en/artist/","Deezer artist page",None,"Codervini"),
    ("Amazon Music","https://music.amazon.com/artists/","Amazon Music artist page",None,"Codervini"),
    ("Pandora","https://www.pandora.com/artist/","Pandora artist page",None,"Codervini"),

    # Purchase / Download
    ("Bandcamp","https://","Bandcamp artist page","c550166e-0548-4a18-b1d4-e2ae423a3e88","MusicBrainz"),
    ("CD Baby","https://store.cdbaby.com/Artist/","CD Baby artist page","4c21e5f5-2960-4abc-88a1-62ce491bb96e","MusicBrainz"),
    ("iTunes","https://music.apple.com/","iTunes artist page",None,"Codervini"),
    ("Purchase Download","https://","Page where music can be purchased for download","f8319a2f-f824-4617-81c8-be6560b3b203","MusicBrainz"),
    ("Purchase Mail Order","https://","Page where music can be purchased by mail order","611b1862-67af-4253-a64f-34adba305d1d","MusicBrainz"),
    ("Free Download","https://","Page where music can be downloaded for free","34ae77fe-defb-43ea-95d4-63c7540bac78","MusicBrainz"),
     ("Free Streaming","https://","Page where music can be streamed for free","769085a1-c2f7-4c24-a532-2375a77693bd","MusicBrainz"),

    # Databases / Reference
    ("MusicBrainz","https://musicbrainz.org/artist/","MusicBrainz artist page",None,"Codervini"),
    ("Discogs","https://www.discogs.com/artist/","Discogs artist page","04a5b104-a4c2-4bac-99a1-7b837c37d9e4","MusicBrainz"),
    ("Last.fm","https://www.last.fm/music/","Last.fm artist page","08db8098-c0df-4b78-82c3-c8697b4bba7f","MusicBrainz"),
    ("AllMusic","https://www.allmusic.com/artist/","AllMusic artist page","6b3e3c85-0002-4f34-aca6-80ace0d7e846","MusicBrainz"),
    ("Wikidata","https://www.wikidata.org/wiki/","Wikidata entity page","689870a4-a1e4-4912-b17f-7b2664215698","MusicBrainz"),
    ("Wikipedia","https://en.wikipedia.org/wiki/","Wikipedia article","29651736-fa6d-48e4-aadc-a557c6add1cb","MusicBrainz"),
    ("IMDb","https://www.imdb.com/name/","IMDb page","94c8b0cc-4477-4106-932c-da60e63de61c","MusicBrainz"),
    ("IMSLP","https://imslp.org/wiki/","IMSLP page for classical works","8147b6a2-ad14-4ce7-8f0a-697f9a31f68f","MusicBrainz"),
    ("SecondHandSongs","https://secondhandsongs.com/artist/","SecondHandSongs page","79c5b84d-a206-4f4c-9832-78c028c312c3","MusicBrainz"),
    ("Setlist.fm","https://www.setlist.fm/setlists/","Setlist.fm artist page","bf5d0d5e-27a1-4e94-9df7-3cdc67b3b207","MusicBrainz"),
    ("Songkick","https://www.songkick.com/artists/","Songkick artist page","aac9c4bc-a5b9-30b8-9839-e3ac314c6e58","MusicBrainz"),
    ("Bandsintown","https://www.bandsintown.com/","Bandsintown artist page","ea45ed3d-2d5e-456e-8c32-94b6f51426e2","MusicBrainz"),
    ("VGMdb","https://vgmdb.net/artist/","VGMdb page for video game/anime music artists","0af15ab3-c615-46d6-b95b-a5fcd2a92ed9","MusicBrainz"),
    ("VIAF","https://viaf.org/viaf/","Virtual International Authority File ID","e8571dcc-35d4-4e91-a577-a3382fd84460","MusicBrainz"),
    ("CPDL","https://www.cpdl.org/wiki/index.php/","Choral Public Domain Library page","991d7d60-01ee-41de-9b62-9ef3f86c2447","MusicBrainz"),
    ("BookBrainz","https://bookbrainz.org/creator/","BookBrainz page","f82f9342-a08d-46b7-ab7a-d8b6330c805d","MusicBrainz"),

    # Content
    ("Lyrics Page","https://","Page containing lyrics for the artist","e4d73442-3762-45a8-905c-401da65544ed","MusicBrainz"),
    ("Blog","https://","Artist blog","eb535226-f8ca-499d-9b18-6a144df4ae6f","MusicBrainz"),
    ("Biography","https://","Online biography of the artist","78f75830-94e1-4138-8f8a-643e3bb21ce5","MusicBrainz"),
    ("Discography Page","https://","Online discography of the artist's works","4fb0eeec-a6eb-4ae3-ad52-b55765b94e8f","MusicBrainz"),
    ("Interview","https://","URL containing an interview with the artist","1f171391-1f98-4f45-b191-038ec3b12395","MusicBrainz"),
    ("Image","https://","A pictorial image of the artist","221132e9-e30e-43f2-a741-15afc4c5fa7c","MusicBrainz"),
    ("Fan Page","https://","Fan-created website for the artist","f484f897-81cc-406e-96f9-cd799a04ee24","MusicBrainz"),
    ("Online Community","https://","Online community or forum for the artist","35b3a50f-bf0e-4309-a3b4-58eeed8cee6a","MusicBrainz"),
    ("Art Gallery","https://","Art gallery page e.g. DeviantArt, pixiv","8203341a-27be-40bb-b755-08d8ca9d7a9c","MusicBrainz"),

    # Funding / Tickets
    ("Crowdfunding","https://","Crowdfunding page e.g. Kickstarter, Indiegogo","93883cf6-e818-4938-990e-75863f8db2d3","MusicBrainz"),
    ("Patronage","https://","Patronage/donation page e.g. Patreon, PayPal.me","6f77d54e-1d81-4e1a-9ea5-37947577151b","MusicBrainz"),
    ("Ticketing","https://","Ticket purchase page for events","34beaf28-cbdd-4bf7-bc41-e7de18135245","MusicBrainz"),

    # Fallback
    ("Other","https://","External link that does not fit any other category",None,"Codervini"),
    ]
    for i in link_types:
            insert_multiple_columns_data(LinkTypeLookup,{"name":i[0],"base_url":i[1],"description":i[2],"alt_type_id":i[3],"ingestion_source":i[4]})
    logger.info(" Links Type Lookup Seeded")

def seed_work_type_lookup():
    work_types = [
    {"name": "Aria",            "description": "A self-contained piece for one voice usually with orchestral accompaniment. Most common inside operas, but also appear in cantatas, oratorios and concert arias."},
    {"name": "Audio drama",     "description": "A dramatized, purely acoustic performance, broadcast on radio or published on an audio medium (tape, CD, etc.)."},
    {"name": "Ballet",          "description": "Music composed to be used, together with a choreography, for a ballet dance production."},
    {"name": "Beijing opera",   "description": "A form of traditional Chinese theatre which combines music, vocal performance, mime, dance, and acrobatics."},
    {"name": "Cantata",         "description": "A vocal (often choral) composition with an instrumental (usually orchestral) accompaniment, typically in several movements."},
    {"name": "Concerto",        "description": "A musical work for soloist(s) accompanied by an orchestra."},
    {"name": "Étude",           "description": "An instrumental musical composition, usually of considerable difficulty, designed to provide practice material for perfecting a particular technical skill."},
    {"name": "Incidental music","description": "Music written as background for (usually) a theatre play."},
    {"name": "Madrigal",        "description": "A type of secular vocal music composition. In its original form, it had no instrumental accompaniment, although accompaniment is much more common in later madrigals."},
    {"name": "Mass",            "description": "A choral composition setting the invariable portions of the Christian Eucharistic liturgy (Kyrie - Gloria - Credo - Sanctus - Benedictus - Agnus Dei) to music."},
    {"name": "Motet",           "description": "A term that applies to different types of (usually unaccompanied) choral works. What exactly is a motet depends quite a bit on the period."},
    {"name": "Musical",         "description": "A form of theatrical performance that combines songs, spoken dialogue, acting, and dance."},
    {"name": "Opera",           "description": "A dramatised work (text + musical score) for singers and orchestra/ensemble. In true operas all dialog is sung, through arias and recitatives, but some styles of opera include spoken dialogue."},
    {"name": "Operetta",        "description": "A genre of light opera, in terms both of music and subject matter. Operettas are generally short and include spoken parts."},
    {"name": "Oratorio",        "description": "A large (usually sacred) musical composition including an orchestra, a choir, and soloists. Usually not performed theatrically (it lacks costumes, props and strong character interaction)."},
    {"name": "Overture",        "description": "Generally, the instrumental introduction to an opera. Independent ('concert') overtures also exist, which are generally programmatic works shorter than a symphonic poem."},
    {"name": "Partita",         "description": "An instrumental piece composed of a series of variations, very similar to a suite by its current definition."},
    {"name": "Play",            "description": "A form of literature usually consisting of scripted dialogue between characters, intended for theatrical performance rather than just reading."},
    {"name": "Poem",            "description": "A literary piece, generally short and in verse, where words are usually chosen for their sound and for the images and ideas they suggest."},
    {"name": "Prose",           "description": "Literary works written in prose — relatively ordinary language without metrical structure (e.g. novels, short stories, essays)."},
    {"name": "Quartet",         "description": "A musical composition scored for four voices or instruments."},
    {"name": "Song",            "description": "A composition for voice, with or without instruments, performed by singing. The most common form in folk and popular music, also fairly common in a classical context ('art songs')."},
    {"name": "Song-cycle",      "description": "A group of songs designed to be performed in a sequence as a single entity, usually by the same composer using words from the same poet or lyricist."},
    {"name": "Sonata",          "description": "A general term for small scale (very often solo or solo + keyboard) instrumental works, initially in baroque music."},
    {"name": "Soundtrack",      "description": "Music that accompanies a film, TV program, videogame, or even book."},
    {"name": "Suite",           "description": "An ordered set of instrumental or orchestral pieces normally performed in a concert setting. May be extracts from a ballet or opera, or entirely original movements."},
    {"name": "Symphonic poem",  "description": "A piece of programmatic orchestral music, usually in a single movement, that evokes a painting, landscape, poem, story or other non-musical source."},
    {"name": "Symphony",        "description": "An extended composition, almost always scored for orchestra without soloists."},
    {"name": "Zarzuela",        "description": "A Spanish lyric-dramatic work that alternates between spoken and sung scenes, incorporating operatic and popular song, as well as dance."},
    ]
    for i in work_types:
                insert_multiple_columns_data(WorkTypeLookup,{"name":i["name"],"description":i["description"]})
    logger.info(" Work Type Lookup Seeded")

def seed_iso_language_lookup():
    import importlib.metadata

    import pycountry

    version = importlib.metadata.version("pycountry")
    ingestion_source = f"pycountry v{version}: iso639-3"

    for lang in pycountry.languages:
        insert_multiple_columns_data(ISOLanguageLookup, {
            "name":             lang.name,
            "iso_639_1":        getattr(lang, "alpha_2",      None),
            "iso_639_2":        getattr(lang, "bibliographic", None) ,
            "iso_639_3":        lang.alpha_3,
            "is_active":        lang.type == "L",
            "ingestion_source": ingestion_source,
        })

    logger.info(" ISO Language Lookup Seeded")

def seed_artist_roles_lookup():
    ARTIST_ROLES = [
    # --- MB: Artist-Work only ---
    ("writer",                 "Wrote the music and/or the words (lyrics, libretto, etc.) when no more specific information is available. Also used for writers of literary works."),
    ("composer",               "Wrote the music (not necessarily the lyrics) for a work."),
    ("lyricist",               "Wrote the lyrics for a work."),
    ("librettist",             "Wrote the libretto for a work."),
    ("revised by",             "Revised a work, usually the original composer at a later date."),
    ("scriptwriter",           "Wrote an original script for a dramatized work, such as an audio drama."),
    ("translator",             "Translated the lyrics/libretto of a work."),
    ("reconstructed by",       "Reconstructed a work (usually one where the score was lost) to make it ready for performance."),
    ("adapter",                "Adapted a work, generally from a different medium (e.g. prose into an audio drama, or a stage musical into a film musical)."),
    ("previous attribution",   "Artist (generally a composer) the work was previously attributed to, but who is now confirmed or strongly suspected not to be the real author."),
    ("commissioned",           "Commissioned the work. Most common for classical works, but also exists in other genres."),
    ("premiere",               "Gave the first performance of the work; mostly relevant for classical music."),
    ("named after artist",     "The artist who inspired the work's name."),
    ("named after work",       "The work that inspired this artist's name."),

    # --- MB: Artist-Recording only ---
    ("performer",              "Performed on this recording."),
    ("instrument",             "Performed one or more instruments on this recording."),
    ("vocal",                  "Performed vocals on this recording."),
    ("performing orchestra",   "An orchestra that performed on this recording."),
    ("conductor",              "Conducted an orchestra, band or choir on this recording."),
    ("chorus master",          "Chorus master of a choir that performed on this recording."),
    ("concertmaster",          "Concertmaster/leader of an orchestra or band on this recording."),
    ("audio director",         "Responsible for the creative realization of an audio project (such as an audio drama or audiobook), usually based on a written template and involving voice actors."),
    ("compiler",               "Selected the tracks and their sequence for a compilation. For tracks pitched or blended into each other, use mix_dj instead."),
    ("mix-DJ",                 "DJ who mixed a DJ-mix recording."),
    ("remixer",                "Remixed the recording by taking one or more other tracks, substantially altering them and mixing them with other material. Includes mash-up and sample-based artists."),
    ("samples from artist",    "The recording contains samples from material by this artist. Use only if the specific sampled recording cannot be identified."),
    ("video appearance",       "Appears in a music video but does not perform on the audio track."),
    ("video director",         "Director of the video recording."),
    ("animation",              "Worked on animation for a video recording."),
    ("artwork",                "Provided artwork when no more specific information is available."),
    ("design",                 "Did design work for the recording."),
    ("graphic design",         "Did the graphic design/layout, arranging content into a coherent and aesthetically pleasing whole."),
    ("illustration",           "Did illustration work for the recording."),
    ("cinematographer",        "Cinematographer / director of photography for the video recording."),
    ("producer",               "Responsible for the creative and practical day-to-day aspects of making a musical recording."),
    ("engineer",               "Engineer who performed a general engineering role."),
    ("audio",                  "Audio engineer: works with machines used to generate or modify sound, such as effects processors and digital audio equipment, in analogue or digital form."),
    ("mastering",              "Mastering engineer. Deprecated at recording level in MB; add mastering engineers at the release level."),
    ("sound",                  "Sound engineer: ensures sounds reach the microphones cleanly, without unwanted resonance or noise (acoustical engineering)."),
    ("mix",                    "Mix engineer: used a mixing console to mix recorded tracks into a single piece suitable for release."),
    ("recording",              "Recording engineer: committed the performance to tape or another recording medium."),
    ("field recordist",        "Recording engineer who recorded field recordings for the recording."),
    ("programming",            "Programmed electronic instruments (usually synthesizers or drum machines) used on the recording."),
    ("editor",                 "Connected disparate elements of the recording or redistributed material from the sessions; may include producing radio edits."),
    ("balance",                "Balance engineer of the recording."),
    ("sound effects",          "Did the sound effects for the recording."),
    ("legal representation",   "Person or firm that provided legal representation for the recording."),
    ("phonographic copyright", "Holds the phonographic copyright (℗) for the recording."),
    ("video copyright",        "Holds the copyright (©) for the video."),
    ("booking",                "Responsible for booking the studio or performance venue where the recording was made."),
    ("artists and repertoire", "Talent scouting, overseeing an artist's artistic development, and acting as liaison between artists and labels."),
    ("creative direction",     "Provided general creative inspiration during the recording without contributing to the writing or performance."),
    ("art direction",          "Did the art direction for the recording."),
    ("design illustration",    "Did design or illustration for the track."),
    ("photography",            "Photographs by this person or agency are included as part of the recording."),
    ("instrument technician",  "Instrument technician for the recording. Also used for piano tuner credits and similar."),

    # --- MB: shared by Artist-Work and Artist-Recording ---
    ("arranger",               "Arranged a tune into a form suitable for performance. 'Arrangement' is a catch-all term for processes that turn a composition into a form playable by a specific type of ensemble."),
    ("instrument arranger",    "Arranged the instrumental parts of a tune into a form suitable for performance."),
    ("vocal arranger",         "Arranged the vocal parts of a tune into a form suitable for performance."),
    ("orchestrator",           "Adapted a composition for orchestra while keeping the musical substance essentially unchanged; also writes the scores, deciding which instruments play which notes."),
    ("choreographer",          "Choreographer for the work or video recording (often a ballet)."),
    ("publishing",             "Publisher of the work. Not the same concept as the record label. MB prefers publishers to be added on works."),
    ("dedication",             "The work or recording is dedicated to this artist (e.g. 'dedicated to the memory of ...')."),
    ("misc",                   "Miscellaneous support role not covered by other relationship types, usually stated in the liner notes."),

    # --- MCA-specific (no direct MB type) ---
    ("main artist",         "Primary credited artist on a recording or release."),
    ("featured",            "Guest or featured artist credited on a recording."),
    ("cover artist",        "Performs a cover version of another artist's original work."),
    ("original performer",  "The artist who first recorded or performed a work.")
    ]
    for i in ARTIST_ROLES:
        insert_multiple_columns_data(ArtistRolesLookup,{"name":i[0],"description":i[1]})

    logger.info(" Artist Roles Type Lookup Seeded")

def seed_credit_source_lookup():
    CREDIT_SOURCE_SEED = [
    # --- Core music metadata DBs ---
    ("musicbrainz",         "https://musicbrainz.org",              "Open community music encyclopedia with detailed credits and relationships."),
    ("discogs",             "https://www.discogs.com",              "Community-built database of physical and digital release credits and labels."),
    ("allmusic",            "https://www.allmusic.com",             "Professionally curated music database with credits, biographies and reviews."),
    ("gracenote",           "https://www.gracenote.com",            "Commercial music metadata and audio fingerprinting service used widely in consumer electronics."),
    ("theaudiodb",          "https://www.theaudiodb.com",           "Community music database with artist bios, artwork and social links."),
    ("jaxsta",              "https://jaxsta.com",                   "Official music credits database sourced from major labels and distributors. Went into hibernation Dec 2025."),
    ("secondhandsongs",     "https://secondhandsongs.com",          "User-generated database of cover versions and samples with work-level attribution."),
    ("whosampled",          "https://www.whosampled.com",           "Community database of samples, covers and remixes with source attribution."),
    ("rate_your_music",     "https://rateyourmusic.com",            "Community-rated music catalog with discography and release metadata."),
    ("sound_credit",        "https://soundcredit.com",              "Multimodal platform for entering and editing official music credits."),
    ("imvdb",               "https://imvdb.com",                    "Internet Music Video Database; tracks credits for music videos."),

    # --- Lyrics & annotations ---
    ("genius",              "https://genius.com",                   "Lyrics and song annotation platform with songwriter and producer credits."),
    ("musixmatch",          "https://www.musixmatch.com",           "Lyrics database and audio recognition platform with track metadata."),

    # --- Streaming platforms (carry metadata in their APIs) ---
    ("spotify",             "https://www.spotify.com",              "Streaming platform; provides track, artist and album metadata via Web API."),
    ("apple_music",         "https://music.apple.com",              "Apple Music / iTunes catalog metadata via the iTunes Search and MusicKit APIs."),
    ("deezer",              "https://www.deezer.com",               "Streaming platform providing track and artist metadata via public API."),
    ("tidal",               "https://tidal.com",                    "Hi-fi streaming platform with track and artist metadata including credits on some releases."),
    ("qobuz",               "https://www.qobuz.com",                "Hi-res streaming and download platform with detailed album and credits metadata."),
    ("amazon_music",        "https://music.amazon.com",             "Amazon Music streaming catalog with track and artist metadata."),
    ("youtube_music",       "https://music.youtube.com",            "YouTube Music catalog metadata accessible via YouTube Data API."),
    ("soundcloud",          "https://soundcloud.com",               "Audio platform with user-uploaded track and artist metadata via public API."),
    ("bandcamp",            "https://bandcamp.com",                 "Artist-direct platform with release and credit metadata on album pages."),
    ("beatport",            "https://www.beatport.com",             "Electronic music store and streaming platform with track and label metadata."),
    ("napster",             "https://www.napster.com",              "Music streaming platform with track and artist metadata via API."),

    # --- Fingerprinting & identification ---
    ("acoustid",            "https://acoustid.org",                 "Open-source audio fingerprinting service linked to MusicBrainz recordings."),
    ("acrcloud",            "https://www.acrcloud.com",             "Commercial audio fingerprinting and music recognition service."),
    ("shazam",              "https://www.shazam.com",               "Audio recognition service with track and artist metadata."),

    # --- Rights & royalty DBs ---
    ("the_mlc",             "https://www.themlc.com",               "US Mechanical Licensing Collective; authoritative database of musical works and recording-to-work mappings."),
    ("ascap",               "https://www.ascap.com",                "US PRO; Songview repertoire search with songwriter and publisher credits."),
    ("bmi",                 "https://www.bmi.com",                  "US PRO; repertoire database with songwriter and publisher credits."),
    ("sesac",               "https://www.sesac.com",                "US PRO; repertoire and licensing data for affiliated songwriters and publishers."),
    ("gmr",                 "https://www.globalmusicroyalties.com", "US PRO representing select major artists; part of Songview from Sep 2025."),
    ("socan",               "https://www.socan.com",                "Canadian PRO with public repertoire search for songwriter and publisher credits."),
    ("prs",                 "https://www.prsformusic.com",          "UK PRO; repertoire database with songwriter and publisher credits."),
    ("sacem",               "https://www.sacem.fr",                 "French PRO; repertoire database with songwriter and publisher credits."),
    ("cisac",               "https://www.cisac.org",                "Global confederation of authors and composers societies; governs ISWC and IPI standards."),
    ("isni",                "https://www.isni.org",                 "International Standard Name Identifier; authoritative IDs for creative contributors."),
    ("wikidata",            "https://www.wikidata.org",             "Structured knowledge base providing artist identifiers and external links via SPARQL."),

    # --- Structured identifier sources ---
    ("credits_fm",          "https://credits.fm",                   "Open CC-BY database cross-verifying ISRC, ISWC, IPI, ISNI and UPC across MLC, MusicBrainz, CISAC and streaming platforms."),

    # --- Genre-specific DBs ---
    ("encyclopaedia_metallum", "https://www.metal-archives.com",    "Comprehensive heavy metal encyclopedia with band and release credits."),
    ("vgmdb",               "https://vgmdb.net",                    "Database for video game, anime and doujin music soundtracks with detailed credits."),

    # --- General knowledge ---
    ("wikipedia",           "https://www.wikipedia.org",            "General encyclopaedia used as supplementary artist biography and context source."),

    # --- File-level / local sources ---
    ("embedded_tags",       None,                                   "Credit extracted from embedded audio file tags (ID3, Vorbis comment, APEv2, etc.) at import time."),
    ("filename",            None,                                   "Credit inferred from the audio file name at import time."),
    ("liner_notes",         None,                                   "Credit manually extracted from physical or digital release liner notes or booklets."),
    ("user_manual",         None,                                   "Credit entered or corrected manually by the user."),
    ("unknown",             None,                                   "Credit source is not known or was not recorded at ingestion time."),
    ]
    for i in CREDIT_SOURCE_SEED:
            insert_multiple_columns_data(CreditSourceLookup,{"name":i[0],"source_url":i[1],"description":i[2]})

    logger.info(" Credit Source Lookup Seeded")

def seed_version_type_lookup():
    version_type_data = [
    # ── Core ──────────────────────────────────────────────────────────────
    ["other_versions",   "6a76ad99-cc5d-4ebc-a6e4-b2eb2eb3ad98",  "A catch-all for version relationships that don't fit a more specific type."],
    ["original",         None,                                      "The first official studio release of a recording — the canonical version as originally released by the artist."],

    # ── Other versions ─────────────────────────────────────────────────────
    ["a_cappella",       "cb5fdd9f-00a1-4996-8c26-833cac6d5523",  "A version featuring only vocal tracks with all instrumental backing removed (e.g. a hip hop vocal track without the beat)."],
    ["instrumental",     "9fc01a58-7801-4bd2-b07d-61cc7ffacf90",  "A version with all vocals removed, retaining only the musical accompaniment. For karaoke-specific tracks, use karaoke instead."],
    ["karaoke",          "39a08d0e-26e4-44fb-ae19-906f5fe9435d",  "A version with the main vocals removed, designed for karaoke use. May retain backing vocals. Also labelled as: off vocal, backing track, instrumental."],
    ["edit",             "ce01b3ac-dd47-4702-9302-085344f96e84",  "A shortened, censored, or otherwise modified version of the original — includes radio edits trimmed for broadcast and any other streamlined cut."],
    ["music_video",      "ce3de655-7451-44d1-9224-87eb948c205d",  "The audio track corresponding to an official music video release — may differ from the standard single or album mix."],
    ["remaster",         "b984b8d1-76f9-43d7-aa3e-0b3a46999dea",  "An audio-restored version produced from original source tapes or files, improving fidelity without altering the arrangement."],

    # ── Remixes & compilations ─────────────────────────────────────────────
    ["compilation",      "1b6311e8-5f81-43b7-8c55-4bbae71ec00c",  "A single long recording that concatenates multiple other recordings without altering their audio material. If tracks are blended or pitch-shifted, use dj_mix instead."],
    ["dj_mix",           "451076df-61cf-46ab-9921-555cab2f050d",  "A continuous recording assembled by a DJ blending multiple source tracks, typically with pitch and tempo adjustments between them."],
    ["remix",            "bfbdb55a-b857-473a-8f2e-a9c09e45c3f5",  "A reworked version produced by altering the original multitrack elements — changing arrangement, tempo, instrumentation, or genre feel."],
    ["samples_material", "9efd9ce9-e702-448b-8e76-641515e8fe62",  "A recording that contains samples drawn from one or more other recordings."],
    ["mashup",           "579d0b4c-bf77-479d-aa59-a8af1f518958",  "A recording constructed by combining the audio of two or more distinct recordings, typically overlaying vocals from one over the instrumental of another."],

    # ── Commentary ─────────────────────────────────────────────────────────
    ["commentary",       None,                                      "A recording that provides spoken commentary or annotation on another recording — common on DVD/deluxe releases and director's-cut style editions."],
]
    for i in version_type_data:
            insert_multiple_columns_data(VersionTypeLookup,{"name":i[0],"alt_type_id":i[1],"description":i[2]})
    logger.info(" Version Type Lookup Seeded")


def seed_release_type_lookup():
	RELEASE_TYPE_LOOKUP_DATA = [
	    # ── PRIMARY TYPES ─────────────────────────────────────────────────────────
	    (None, "Album", "Long Play (LP) release generally consisting of previously unreleased material."),
	    (None, "Single", "A release with one main song and possibly additional tracks or remixes."),
	    (None, "EP", "Extended Play release, shorter than a full LP. Tracks are usually exclusive to the EP."),
	    (None, "Broadcast", "Episodic release originally broadcast via radio, television, or the Internet, including podcasts."),
	    (None, "Other", "Any release that does not fit or cannot decisively be placed in any other primary type category."),

	    # ── SECONDARY TYPES ───────────────────────────────────────────────────────
	    (None, "Compilation", "A collection of recordings from various sources; e.g. best-of, retrospective, rarities, or various-artists collections. Use in addition to, not instead of, other types."),
	    (None, "Soundtrack", "The musical score to a movie, TV series, stage show, video game, or other medium."),
	    (None, "Spokenword", "Non-music spoken word releases."),
	    (None, "Interview", "A release containing an interview, generally with an artist."),
	    (None, "Audiobook", "A book read by a narrator without music."),
	    (None, "Audio Drama", "An audio-only performance of a play, usually with multiple performers rather than a single narrator."),
	    (None, "Live", "A release that was recorded live."),
	    (None, "Remix", "A release that primarily contains remixed material."),
	    (None, "DJ-mix", "A sequence of recordings blended into a continuous flow of music by a DJ."),
	    (None, "Mixtape/Street", "Promotional release common in rap/hip-hop. Often not label-sanctioned."),
	    (None, "Demo", "Distributed for limited circulation; used to pitch music to labels, producers, or other artists."),
	    (None, "Field Recording", "A release mostly consisting of field recordings such as nature sounds or city/industrial noise."),

	    # ── RELEASE-GROUP ↔ RELEASE-GROUP RELATIONSHIP TYPES ─────────────────────
	    ("38278b3b-30e6-304c-b0db-5ba701eb0268", "Covers and Versions", None),
	    ("62beff0a-679c-43f3-8fe6-f6c8ed8581e4", "Live Performance", "Used to indicate that a release group is a live performance of a studio release group."),
	    ("7c303515-05a8-46fc-baae-d15d76cef286", "Translated Version", "Used to indicate that a release group is a translated version of another."),
	    ("26ce3301-cf1f-4ce4-a7e2-9670f9a9e1d5", "Re-recording", "Used to indicate that a release group is a re-recording of another, i.e. when an artist performs a new studio rendition of their own album."),
	    ("cf02e524-9d5b-46b7-a88e-329737395818", "Cover", "Used to indicate that a release group is a cover version of another release group, i.e. when an artist performs a new rendition of another artist's album."),
	    ("3494ba38-4ac5-40b6-aa6f-4ac7546cd104", "Remixes and Compilations", None),
	    ("d3286b50-a9d9-4cc3-94ad-cd7e2ffc787a", "DJ-mix Of", "Links a release group containing a DJ-mixed version of a release to the release group containing the source release."),
	    ("04e0449b-6fb0-48f6-8b9d-0bd41d9b8d76", "Remix Of", "Links a remix release group to the source release group; indicates the release group includes remixed versions of all or most of the tracks in the other release group."),
	    ("03786c2a-cd9d-4148-b3ea-35ea61de1283", "Mashes Up", "Used to indicate that the release group is a mash-up of two or more other release groups."),
	    ("fcf680a9-6871-4519-8c4b-8c6549575b35", "Single From", "Indicates that a single or EP release group includes at least one track taken from an album release group."),
	    ("6d3242b9-0eb5-45c7-bf07-303aaff46d0f", "Excerpt From", "Indicates a release group is an excerpt from another, such as highlights of a box set or a long opera."),
	    ("589447ea-be2c-46cc-b9e9-469e1d06e18a", "Included In", "Indicates that a release group was included in another, e.g. linking albums to box sets or compilations that contain them."),
	    ("10476d36-e9f0-40ac-9318-339399bdeadc", "Commentary", "Links a release group to another containing official commentary for it, usually the artist talking about each specific track in an album."),

	    # ── RELEASE ↔ RELEASE RELATIONSHIP TYPES ─────────────────────────────────
	    ("3676d4aa-2fa7-435f-b83f-cdbbe4740938", "Covers and Versions (Release)", None),
	    ("fc399d47-23a7-4c28-bfcf-0607a562b644", "Transl-tracklisting", "Indicates that one release is identical to another but the release title and track titles have been translated into another language or transliterated into another script."),
	    ("48e327b5-2d04-4518-93f1-fed5f0f0fa3c", "Remaster", "Links two releases where one is a remaster of the other, usually to improve audio quality or adjust for modern playback equipment. Generally does not involve artistically important changes."),
	    ("7918eb7f-bfb0-4245-91fd-3a0e86e13841", "Replaced By", "Links a withdrawn release to the new release put out to replace it."),
	    ("7ad3c97e-e524-4d9a-a384-2b1407f4939b", "Supporting Release", "Indicates that a release was released in support of another release, to increase sales of an album or create publicity for it."),
	    ("6d08ec1e-a292-4dac-90f3-c398a39defd5", "Part of Set", "DEPRECATED. Previously used for multi-disc sets; enter a release with multiple discs as a single release containing multiple discs instead."),

	    # ── RELEASE-GROUP ↔ SERIES / EVENT RELATIONSHIP TYPES ────────────────────
	    ("01018437-91d8-36b9-bf89-3f885d53b5bd", "Part Of", "Indicates that the release group is part of a series."),
	    ("c610b838-612f-4d9d-8527-0e59849b7d7e", "Recorded During", "Links a release group to the event series (tour, residency, etc.) it was recorded during."),
	    ("72e1f4d8-011b-49ab-bba4-6990981c972e", "Tour in Support Of", "Links a concert tour with the release group (generally an album) the tour is connected with."),
	    ("5d8f5a7d-8a7b-4ca1-abe2-d2d4861350cd", "Named After Release Group", "Indicates the release group that inspired a series' name."),
	]
	for item in RELEASE_TYPE_LOOKUP_DATA:
		insert_multiple_columns_data(ReleaseTypeLookup,{"alt_type_id": item[0], "name": item[1], "description": item[2]})
	logger.info(" Release Type Lookup Seeded")

def seed_media_format_lookup():
    from datetime import date

    MEDIA_FORMAT_DATA = [
        # (name, rarity, description, date_of_creation)

        # ── CD family ───────────────────────────────────────────────────────────
        ("Compact Disc",            "Widespread",   "PCM; available in 120mm and 80mm formats.",                                                        date(1982, 1, 1)),
        ("Copy Control CD",         "Common?",      "Copy-protected CD variant; went out of favor by end of 2006.",                                     date(2001, 1, 1)),
        ("Data CD",                 None,           "CD used for data storage rather than audio.",                                                       None),
        ("DTS CD",                  "Very Rare",    "a.k.a. 5.1 Music Disc — DTS Audio.",                                                              date(1992, 1, 1)),
        ("Enhanced CD",             "Common? Rare?","a.k.a E-CD, CD-Extra, CD-Plus & CD+ — combines music and data tracks in separate sessions.",       date(1995, 1, 1)),
        ("HDCD",                    "Rare",        "High Definition Compatible Digital. Enhanced sound recording compatible with standard Audio CD.",   date(1995, 1, 1)),
        ("Mixed Mode CD",           None,           "CD containing both data and audio in one session; typically first track is data, rest are audio.", None),
        ("CD-R",                    "Common?",      "Recordable CD; write-once optical disc.",                                                          date(1995, 1, 1)),
        ("8cm CD",                  None,           "80mm diameter Compact Disc, commonly used for singles.",                                            date(1987, 1, 1)),
        ("Blu-spec CD",             "Common",       "PCM; CD manufactured using Blu-spec process for improved quality.",                                date(2008, 1, 1)),
        ("Minimax CD",              None,           "Minimax-format Compact Disc.",                                                                     None),
        ("SHM-CD",                  "Common",       "Super High Material CD. PCM. First re-issues released 21 November 2007.",                         date(2007, 1, 1)),
        ("HQCD",                    None,           "High Quality CD; uses a special polycarbonate material for improved sound.",                       date(2008, 1, 1)),
        ("CD+G",                    "Rare",         "Audio CD with Graphics, usually used for karaoke.",                                                date(1985, 1, 1)),
        ("8cm CD+G",                None,           "80mm diameter CD+G disc.",                                                                        None),
        ("8cm CD-R",                None,           "Recordable 80mm diameter CD.",                                                                    None),
        ("Minimax CD",              None,           "Minimax-format Compact Disc.",                                                                    None),
        ("CD-i",                    "Rare",         "Compact Disc Interactive; Philips multimedia format released in 1991 using the Green Book standard.",  date(1991, 1, 1)),

        # ── Vinyl family ─────────────────────────────────────────────────────────
        ("Vinyl",                   "Common",       "Analog gramophone record with lateral grooves. Monaural (1948), stereo (1957), quad (1971).",      date(1948, 1, 1)),
        ("7\" Vinyl",               "Common",       "17cm vinyl single.",                                                                              None),
        ("10\" Vinyl",              None,           "25cm vinyl record.",                                                                              None),
        ("12\" Vinyl",              "Common",       "30cm vinyl record.",                                                                              None),
        ("3\" Vinyl",               "Rare",         "8cm vinyl record (\"8ban\"); originated in Japan in the late 1980s.",                             date(1988, 1, 1)),
        ("Flexi-disc",              "Common?",      "Phonosheet / Sonosheet / Soundsheet; thin flexible vinyl record.",                                date(1962, 1, 1)),
        ("7\" Flexi-disc",          "Common?",      "17cm flexi-disc.",                                                                               None),
        ("VinylDisc",               "Rare?",        "Two-fused-layer disc: silver digital layer (CD or DVD) plus a vinyl record groove on top.",       date(2007, 1, 1)),
        ("VinylDisc (Vinyl side)",  None,           "Vinyl playback side of a VinylDisc hybrid.",                                                     None),
        ("VinylDisc (CD side)",     None,           "CD data side of a VinylDisc hybrid.",                                                            None),
        ("VinylDisc (DVD side)",    None,           "DVD data side of a VinylDisc hybrid.",                                                           None),

        # ── Shellac family ───────────────────────────────────────────────────────
        ("Shellac",                 "Common?",      "Phonogram record made with shellac.",                                                             date(1921, 1, 1)),
        ("7\" Shellac",             None,           "17cm shellac record.",                                                                            None),
        ("10\" Shellac",            None,           "25cm shellac record.",                                                                            None),
        ("12\" Shellac",            None,           "30cm shellac record.",                                                                            None),

        # ── Acetate family ───────────────────────────────────────────────────────
        ("Acetate",                 "Rare?",        "Phonogram record made with acetate instead of vinyl.",                                            None),
        ("7\" Acetate",             None,           "17cm acetate record.",                                                                            None),
        ("10\" Acetate",            None,           "25cm acetate record.",                                                                            None),
        ("12\" Acetate",            None,           "30cm acetate record.",                                                                            None),

        # ── Cassette family ───────────────────────────────────────────────────────
        ("Cassette",                "Common?",      "Analog compact cassette. 1/8 inch wide tape, 1⁷⁄₈ ips. Dolby NR introduced 1970.",              date(1963, 1, 1)),
        ("Microcassette",           "Rare",         "Analog, 1/8 inch wide tape, mostly mono. 2.4 cm/s or 1.2 cm/s.",                                date(1969, 1, 1)),
        ("DCC",                     "Very Rare",    "Digital Compact Cassette; introduced by Philips and Matsushita as successor to analog cassette.", date(1992, 1, 1)),

        # ── DVD family ────────────────────────────────────────────────────────────
        ("DVD",                     None,           "Digital Versatile Disc; general-purpose optical disc format.",                                    date(1996, 1, 1)),
        ("DVD-Audio",               "Rare? Common?","High-resolution audio DVD format; products delayed until mid 2000.",                             date(1999, 1, 1)),
        ("DVD-Video",               "Widespread",   "Consumer digital video DVD. First available Japan November 1996, US March 1997.",                 date(1996, 1, 1)),
        ("DVD-R Video",             None,           "Recordable DVD (DVD-R) authored for video playback; developed by Pioneer 1997.",                 date(1997, 1, 1)),
        ("Data DVD",                None,           "DVD used for data storage.",                                                                      None),
        ("Data DVD-R",              None,           "Recordable DVD-R used for data storage.",                                                        None),
        ("DualDisc",                "Common?",      "Audio on one side (non-redbook), DVD on the other.",                                             date(2003, 1, 1)),
        ("DualDisc (CD side)",      None,           "CD audio side of a DualDisc.",                                                                   None),
        ("DualDisc (DVD-Video side)",None,          "DVD-Video side of a DualDisc.",                                                                  None),
        ("DualDisc (DVD-Audio side)",None,          "DVD-Audio side of a DualDisc.",                                                                  None),
        ("DualDisc (DVD side)",     None,           "Generic DVD side of a DualDisc.",                                                                None),
        ("DVDplus",                 "Rare",         "Hybrid disc: CD on one side, DVD on the other.",                                                 date(1999, 1, 1)),
        ("DVDplus (CD side)",       None,           "CD side of a DVDplus hybrid disc.",                                                              None),
        ("DVDplus (DVD-Video side)",None,           "DVD-Video side of a DVDplus hybrid disc.",                                                       None),
        ("DVDplus (DVD-Audio side)",None,           "DVD-Audio side of a DVDplus hybrid disc.",                                                       None),
        ("MiniDVD",                 None,           "8cm (3-inch) DVD disc; used in DVD-based camcorders and some commercial releases.",               date(2004, 1, 1)),
        ("MiniDVD-Video",           None,           "8cm DVD-Video disc.",                                                                            None),
        ("MiniDVD-Audio",           None,           "8cm DVD-Audio disc.",                                                                            None),
        ("Minimax DVD-Video",       None,           "Minimax-format DVD-Video disc.",                                                                 None),
        ("Minimax DVD-Audio",       None,           "Minimax-format DVD-Audio disc.",                                                                 None),
        ("Minimax DVD",             None,           "Minimax-format DVD disc.",                                                                       None),

        # ── Blu-ray family ───────────────────────────────────────────────────────
        ("Blu-ray",                 "Common",       "High-definition optical disc format.",                                                            date(2006, 1, 1)),
        ("Blu-ray-R",               None,           "Recordable Blu-ray disc.",                                                                       None),
        ("Ultra HD Blu-ray",        None,           "4K UHD optical disc; successor to standard Blu-ray, released February 14 2016.",                 date(2016, 1, 1)),

        # ── SACD family ───────────────────────────────────────────────────────────
        ("SACD",                    "Rare",         "Super Audio CD. High-resolution audio format; intended as CD successor.",                         date(1999, 1, 1)),
        ("SACD (2 channels)",       None,           "Stereo SACD layer.",                                                                             None),
        ("SACD (multichannel)",     None,           "Multichannel SACD layer.",                                                                       None),
        ("Hybrid SACD",             "Rare",         "SACD which also contains an audio layer playable in standard CD players.",                       None),
        ("Hybrid SACD (CD layer)",  None,           "CD-compatible layer of a Hybrid SACD.",                                                          None),
        ("Hybrid SACD (SACD layer)",None,           "SACD layer of a Hybrid SACD (unspecified channel count).",                                       None),
        ("Hybrid SACD (SACD layer, 2 channels)",   None, "Stereo SACD layer of a Hybrid SACD.",                                                       None),
        ("Hybrid SACD (SACD layer, multichannel)", None, "Multichannel SACD layer of a Hybrid SACD.",                                                  None),
        ("SHM-SACD",                "Rare",         "SACD manufactured using Super High Material process. First released 23 June 2010.",              date(2010, 1, 1)),
        ("SHM-SACD (2 channels)",   None,           "Stereo SHM-SACD.",                                                                               None),
        ("SHM-SACD (multichannel)", None,           "Multichannel SHM-SACD.",                                                                         None),

        # ── Digital / download ────────────────────────────────────────────────────
        ("Digital Media",           "Widespread",   "All born-digital releases, in any file format.",                                                  None),
        ("Download Card",           "Common?",      "Physical card with a printed digital download code.",                                             None),
        ("USB Flash Drive",         "Common?",      "Music distributed on a USB flash drive.",                                                         date(2004, 1, 1)),
        ("SD Card",                 None,           "Music distributed on an SD memory card.",                                                         None),
        ("microSD",                 None,           "Music distributed on a microSD memory card.",                                                     None),
        ("slotMusic",               "Common?",      "SanDisk microSD card preloaded with DRM-free MP3 music from major labels.",                      date(2008, 1, 1)),
        ("KiT Album",               None,           "Hybrid physical-digital format: NFC/U-NFC device unlocks album content via app; popularized by K-pop (Kihno/KiTbetter, 2014).", date(2014, 1, 1)),
        ("Playbutton",              "Rare?",        "Wearable badge with built-in MP3 player; music stored in WAV or Ogg Vorbis on 256MB flash; launched February 2011.", date(2011, 1, 1)),
        ("DataPlay",                "Very Rare",    "Small 32mm optical disc (500MB) for portable music; launched 2001 by DataPlay Inc.; failed commercially by late 2002.", date(2001, 1, 1)),

        # ── Tape formats ─────────────────────────────────────────────────────────
        ("DAT",                     "Rare",         "Digital Audio Tape.",                                                                             date(1987, 1, 1)),
        ("Reel-to-reel",            "Rare",         "Analog open-reel magnetic tape recording format.",                                               date(1930, 1, 1)),
        ("8-Track Cartridge",       "Rare?",        "4-track (1962) / 8-track (1965) / Quad 8-track (1970). Analog, 1/4 inch wide tape, 3¾ ips, endless-loop.", date(1962, 1, 1)),
        ("Cartridge",               "Rare?",        "Generic audio cartridge format (4-track, 8-track, Quad 8-track).",                               date(1962, 1, 1)),
        ("PlayTape",                None,           "Compact analog tape cartridge format for consumers.",                                            date(1966, 1, 1)),
        ("HiPac",                   None,           "Successor to PlayTape; introduced August 1971 in Japan only; discontinued 1973.",                date(1971, 1, 1)),

        # ── Optical disc (video/other) ────────────────────────────────────────────
        ("LaserDisc",               "Rare?",        "Analog/digital optical video disc.",                                                              date(1978, 1, 1)),
        ("8\" LaserDisc",           None,           "20cm LaserDisc.",                                                                                None),
        ("12\" LaserDisc",          None,           "30cm LaserDisc.",                                                                                None),
        ("VCD",                     "Rare",         "Video CD. Digital format; precursor to DVD.",                                                    date(1993, 1, 1)),
        ("SVCD",                    "Rare? Common?","Super Video CD. Chinese-developed alternative to DVD-Video.",                                    date(2000, 1, 1)),
        ("CDV",                     "Rare",         "CD Video. Mixed analog/digital video/audio format; began to disappear by 1991.",                 date(1987, 1, 1)),
        ("HD-DVD",                  "Rare?",        "High-Definition DVD; abandoned by 2008.",                                                        date(2005, 1, 1)),
        ("Betamax",                 "Common?",      "Consumer analog videocassette format by Sony; introduced Japan 10 May 1975.",                    date(1975, 1, 1)),
        ("Betacam SP",              "Rare",         "Professional analog videotape format by Sony (1986); industry broadcast standard until late 1990s.", date(1986, 1, 1)),
        ("VHS",                     "Common",       "Consumer analog videocassette format.",                                                           date(1976, 1, 1)),
        ("VHD",                     "Rare",         "Video High Density; capacitance disc video format.",                                             date(1983, 1, 1)),
        ("CED",                     "Very Rare",    "Capacitance Electronic Disc; stylus-in-groove video disc format.",                               date(1981, 1, 1)),
        ("UMD",                     "Rare",         "Universal Media Disk. Proprietary format for PlayStation Portable.",                             date(2004, 1, 1)),
        ("MiniDisc",                "Common",       "Magneto-optical disc using ATRAC compression.",                                                  date(1991, 1, 1)),

        # ── ROM cartridge ─────────────────────────────────────────────────────────
        ("ROM cartridge",           None,           "Read-only memory cartridge; used for games and interactive software on consoles.",                date(1976, 1, 1)),

        # ── Floppy / disk ─────────────────────────────────────────────────────────
        ("Floppy Disk",             "Rare?",        "Magnetic floppy disk used as music distribution medium.",                                        date(1971, 1, 1)),
        ("3.5\" Floppy Disk",       None,           "3.5 inch floppy disk; double-sided HD \"1.44 MB\" disks available from 1986.",                  date(1981, 1, 1)),
        ("5.25\" Floppy Disk",      None,           "5.25 inch floppy disk.",                                                                         date(1976, 1, 1)),
        ("Zip Disk",                None,           "High-capacity removable magnetic disk by Iomega; fell out of favor in early 2000s.",              date(1994, 1, 1)),

        # ── Historical / rare physical ────────────────────────────────────────────
        ("Wax Cylinder",            "Very Rare",    "Mechanical analog recording; hill-and-dale grooves, vertical stylus motion.",                    date(1877, 1, 1)),
        ("Edison Diamond Disc",     "Rare",         "Vertical-cut disc recording by Thomas Edison.",                                                  date(1912, 1, 1)),
        ("Piano Roll",              "Very Rare",    "Mechanical digital; perforated paper roll for player pianos.",                                   date(1883, 1, 1)),
        ("Pathé disc",              "Rare",         "Early vertical-cut gramophone disc by Pathé.",                                                   date(1905, 1, 1)),
        ("Phonograph record",       None,           "Generic phonograph / gramophone record.",                                                         date(1895, 1, 1)),
        ("Tefifon",                 "Rare",         "German cartridge tape format using plastic tape with grooves; produced 1936–1965.",               date(1936, 1, 1)),
        ("Wire recording",          "Rare",         "Analog magnetic wire recording format.",                                                          date(1898, 1, 1)),

        # ── Other ─────────────────────────────────────────────────────────────────
        ("Other",                   "Rare",         "Use for formats not otherwise listed.",                                                           None),
    ]
    for item in MEDIA_FORMAT_DATA:
        insert_multiple_columns_data(MediaFormatLookup,{"name": item[0], "rarity": item[1], "description": item[2],"data_of_creation":item[3]})
    logger.info(" Media Format Lookup Seeded")

def seed_all_lookup():
	'''
	Seeds all lookup tables with predefined data.
	'''
	seed_media_format_lookup()
	seed_alias_types_lookup()
	seed_release_type_lookup()
	seed_version_type_lookup()
	seed_credit_source_lookup()
	seed_artist_roles_lookup()
	seed_work_type_lookup()
	seed_iso_language_lookup()
	seed_link_types_lookup()
	seed_artist_type_lookup()
	seed_alias_types_lookup()
	seed_locale_lookup()
	seed_gender_lookup()
	seed_country_lookup_restcountries()

seed_all_lookup()
