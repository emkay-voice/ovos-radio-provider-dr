# Copyright 2026 emkay-voice
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Danmarks Radio for ovos-media-provider-radio: P1 to P8 with their programmes, a week ahead, and recordings.

The programmes are read from DR's public pages (dr.dk/lyd/oversigt/<day>), one page a day with every station on it, and the
recordings from DR's open podcast feeds. DR reserves its rights to what is on its pages, so this provider is off until the
user has read that and turned it on (`terms`). Only times, titles and a line about each programme are read, for the
household's own use, and nothing is passed on.
"""
import datetime
import html
import json
import re
from email.utils import parsedate_to_datetime
from pathlib import Path

from ovos_broadcast_guide import sure
from ovos_media_provider_radio.provider import Programme, RadioProvider, Station, fetch

GUIDE = "https://www.dr.dk/lyd/oversigt/{day}"
FEED = "https://api.dr.dk/podcasts/v1/feeds/{name}"
STREAM = "https://live-icy.dr.dk/A/A{number}H.mp3"
#: says who is asking
AGENT = {"User-Agent": "ovos-radio-provider-dr (+https://github.com/emkay-voice/ovos-radio-provider-dr)"}
#: DR's own name for it in the guide: (name, the stream's number, what else it is called, among the first)
STATIONS = {
    "p1": ("P1", "03", [], True), "p2": ("P2", "04", [], True), "p3": ("P3", "05", [], True),
    "p4kbh": ("P4 København", "08", ["p4"], False), "p4sjaelland": ("P4 Sjælland", "11", [], False), "p4fyn": ("P4 Fyn", "07", [], False),
    "p4syd": ("P4 Syd", "12", [], False), "p4esbjerg": ("P4 Esbjerg", "15", [], False), "p4trekanten": ("P4 Trekanten", "13", [], False),
    "p4vest": ("P4 Midt & Vest", "09", ["p4 midt og vest", "p4 midtvest"], False), "p4aarhus": ("P4 Østjylland", "14", [], False),
    "p4nord": ("P4 Nordjylland", "10", [], False), "p4bornholm": ("P4 Bornholm", "06", [], False),
    "p5kbh": ("P5 København", "28", ["p5"], False), "p5sjaelland": ("P5 Sjælland", "19", [], False), "p5fyn": ("P5 Fyn", "02", [], False),
    "p5syd": ("P5 Syd", "20", [], False), "p5esbjerg": ("P5 Esbjerg", "26", [], False), "p5trekanten": ("P5 Trekanten", "23", [], False),
    "p5vest": ("P5 Midt & Vest", "17", ["p5 midt og vest", "p5 midtvest"], False), "p5aarhus": ("P5 Østjylland", "24", [], False),
    "p5nord": ("P5 Nordjylland", "18", [], False), "p5bornholm": ("P5 Bornholm", "30", [], False),
    "p6beat": ("P6 Beat", "29", ["p6"], True), "p8jazz": ("P8 Jazz", "22", ["p8"], True)}


def seconds(stamp):
    return int(datetime.datetime.fromisoformat(stamp.replace("Z", "+00:00")).timestamp())


def page_data(page):
    m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', page, re.S)
    if not m:
        raise ValueError("DR's page looks different than it did")
    return json.loads(m[1])["props"]["pageProps"]


def read_series(page):
    """{a programme's name: its own page} of one day's page."""
    return {i["series"]["title"]: i["series"]["presentationUrl"] for schedule in page_data(page)["schedules"] for i in schedule["items"]
            if (i.get("series") or {}).get("presentationUrl") and i["series"].get("isAvailableOnDemand")}


def read_guide(page):
    """{station: [Programme]} of one day's page."""
    out = {}
    for schedule in page_data(page)["schedules"]:
        rows = [Programme(seconds(i["startTime"]), i["title"], seconds(i["endTime"]) if i.get("endTime") else None,
                          (i.get("description") or "").split("\n")[0][:300]) for i in schedule["items"] if i.get("title")]
        out[schedule["channel"]["slug"]] = sorted(rows, key=lambda p: p.start)
    return out


def feed_name(words):
    """Most of DR's feeds are named after the programme: "Hjernekassen på P1" is hjernekassen-pa-p1."""
    for a, b in (("æ", "ae"), ("ø", "o"), ("å", "a"), ("é", "e"), ("ü", "u")):
        words = words.lower().replace(a, b)
    return "-".join(re.findall(r"[a-z0-9]+", words))


def read_feed(text):
    """The recordings in a podcast feed, the newest first; not the teasers for the next one."""
    found = []
    for item in re.findall(r"<item>(.*?)</item>", text, re.S):
        url, title = re.search(r'<enclosure[^>]*url="([^"]+)"', item), re.search(r"<title>(.*?)</title>", item, re.S)
        title = html.unescape(re.sub(r"<!\[CDATA\[(.*?)\]\]>", r"\1", title[1], flags=re.S)).strip() if title else ""
        if url and title and not re.match(r"(teaser|trailer)\b", title, re.I):
            sent = re.search(r"<pubDate>(.*?)</pubDate>", item)
            sent = parsedate_to_datetime(sent[1]) if sent else None
            found.append(Programme(int(sent.timestamp()) if sent else 0, title, url=html.unescape(url[1]), day=sent.date() if sent else None))
    return sorted(found, key=lambda p: -p.start)


class DRProvider(RadioProvider):
    name, title = "dr", "DR"
    why = "Programme times and titles from DR's public pages, for the household's own use, and recordings from DR's podcast feeds."
    terms = json.loads((Path(__file__).parent / "terms.json").read_text(encoding="utf-8"))
    days = 1
    browser = False
    get = staticmethod(lambda address: fetch(address, **AGENT).decode("utf-8", "replace"))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.series = {}                         # the programmes met in the guide: {name: page}

    def stations(self, lang, country):
        return [Station(id_, name, "DR", STREAM.format(number=number), [f"dr {name.lower()}", *says, *[f"dr {s}" for s in says]],
                        f"https://www.dr.dk/lyd/{id_}", main) for id_, (name, number, says, main) in STATIONS.items()]

    def programmes(self, start, end, stations):
        # the day in Denmark that `start` is in, wherever the device is: DR's day begins at five in the morning
        day = datetime.datetime.fromtimestamp(start + 12 * 3600, datetime.timezone.utc).date()
        page = self.get(GUIDE.format(day=day.isoformat()))
        self.series.update(read_series(page))
        return read_guide(page)

    def _feed(self, words):
        """The address of a programme's podcast feed. Its own page has it, when we have met the programme in the guide
        and can read the page (a browser can't); else its name is tried."""
        known = max(self.series, key=lambda title: sure(words, title), default="")
        if known and sure(words, known) >= 0.7:
            try:
                address = page_data(self.get(self.series[known]))["series"].get("podcastUrl")
                if address:
                    return address
            except Exception:  # noqa: BLE001 - another try below
                pass
        name = feed_name(known if known and sure(words, known) >= 0.7 else words)
        return FEED.format(name=name) if name else ""

    def recordings(self, words, lang, day=None):
        address = self._feed(words)
        try:
            return read_feed(self.get(address)) if address.startswith("https://api.dr.dk/") else []
        except Exception as e:  # noqa: BLE001
            if getattr(getattr(e, "response", None), "status_code", None) == 404:
                return []                        # no feed of that name
            raise
