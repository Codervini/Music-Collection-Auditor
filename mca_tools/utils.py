import time
from datetime import date, datetime

import requests
from uuid_extensions import uuid7

from mca.core.logger import set_logger
from mca_tools.cacher.api_cacher import McaCachedSession

logger = set_logger(__name__)


def generate_uuidv7():
    return uuid7()

def api_request_handler(api, session:McaCachedSession, header=None, retries=5):
    for attempt in range(1, retries + 1):
        try:
            match header:
                case None:
                    response = session.get(api)
                case _:
                    response = session.get(api, headers=header)

            logger.info(f"API response: {response} | status={response.status_code} | cached={response.from_cache}")

            if response.status_code == 404:
                logger.warning(f"Resource not found | status={response.status_code} | url={api}")
                response.raise_for_status()

            if response.status_code == 400:
                logger.warning(f"Client-side error | status={response.status_code} | url={api}")
                response.raise_for_status()

            if response.status_code == 200:
                data = response.json()
                logger.debug(f"Response data: {data}")
                if session.service == "musicbrainz" and not response.from_cache:
                    time.sleep(1)
                return data

            logger.warning(f"API request failed | attempt={attempt}/{retries} | status={response.status_code} | url={api}")

            if response.status_code == 503:
                time.sleep(5)
                continue
            response.raise_for_status()
        except requests.exceptions.ConnectionError as e:
            logger.warning(f"Connection error | attempt={attempt}/{retries} | url={api} | error={e}",exc_info=True)
            if attempt < retries:
                time.sleep(5)
                continue
            raise
    raise RuntimeError(f"API request failed after {retries} attempts: {api}")

def coerce_to_date(value: str | None) -> date | None:
    if not value:
        return None
    value = value.strip()
    try:
        if len(value) == 10:  # full date "2019-06-15"
            return date.fromisoformat(value)
        else:  # anything else — year only, year-month, whatever
            return date(int(value[:4]), 1, 1)
    except (ValueError, TypeError):
        return None



def is_valid_full_date(value):
    try:
        return datetime.strptime(value, "%Y-%m-%d").strftime("%Y-%m-%d") == value
    except (ValueError, TypeError):
        return False

def is_valid_yyyy_mm_date(value):
    try:
        return datetime.strptime(value, "%Y-%m").strftime("%Y-%m") == value
    except (ValueError, TypeError):
        return False
def is_valid_yyyy_date(value):
    try:
        return datetime.strptime(value, "%Y").strftime("%Y") == value
    except (ValueError, TypeError):
        return False

def validate_date(possible_dates: list):
	""""
				Handle and rate quality of dates
				3 = YYYY-MM-DD
				2 = YYYY-MM
				1 = YYYY
				[[date,rating]]
				"""

	date = None
	most_info_date  = [-1,-1,-1]   # position [x,y,rating]
	is_found = False
	for x, date_set in enumerate(possible_dates,0):
		for y, p_date in enumerate(date_set, 0):
			if not p_date:
				continue
			if is_valid_full_date(p_date[0]):
				p_date[1] = 3
				date = p_date[0]
				is_found = True
				break
			elif is_valid_yyyy_mm_date(p_date[0]):
				p_date[1] = 2
			elif is_valid_yyyy_date(p_date[0]):
				p_date[1] = 1
			if p_date[1] > most_info_date[2]:
				most_info_date = [x,y,p_date[1]]
		if is_found:
			break
	else:
		logger.warning(f"No full (or None) date found, considering: {possible_dates[most_info_date[0]][most_info_date[1]][0]} |  all dates: {possible_dates}")
		match most_info_date[2]:
			case 1:
				date = f"{possible_dates[most_info_date[0]][most_info_date[1]][0]}-01-01"
			case 2:
				date = f"{possible_dates[most_info_date[0]][most_info_date[1]][0]}-01"
			case _:
				date = None
		logger.warning(f"New Extrapolated date: {date} ")
	return date
