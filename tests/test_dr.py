import json
from types import SimpleNamespace

import pytest
from ovos_radio_provider_dr import STATIONS, DRProvider, feed_name, read_feed, read_guide
from ovos_media_provider_radio.provider import fits

LANGS = ["ca-ES", "da-DK", "de-DE", "en-US", "es-ES", "eu-ES", "fr-FR", "gl-ES", "it-IT", "nb-NO", "nl-NL", "pt-BR", "pt-PT", "sv-SE"]


def html(props):
    return f'<html><script id="__NEXT_DATA__" type="application/json">{json.dumps({"props": {"pageProps": props}})}</script>'


SERIES = {"title": "Det gode program", "presentationUrl": "https://www.dr.dk/lyd/p1/det-gode-program-1", "isAvailableOnDemand": True}
DAY = html({"schedules": [{"channel": {"slug": "p1"}, "items": [
    {"title": "Radioavisen", "startTime": "2026-12-27T05:00:00+00:00", "endTime": "2026-12-27T05:03:00+00:00", "description": None},
    {"title": "Det gode program: Om tid", "startTime": "2026-12-27T04:00:00+00:00", "endTime": "2026-12-27T05:00:00+00:00",
     "description": "Om tid.\nVært: En", "series": SERIES}]}]})
FEED = """<rss><channel><title>Det gode program</title>
<item><title>TEASER: Snart</title><enclosure url="https://api.dr.dk/t.mp3"/></item>
<item><title><![CDATA[Om tid & rum]]></title><enclosure length="1" url="https://api.dr.dk/a.mp3?x=1&amp;y=2"/></item></channel></rss>"""


def test_the_guide():
    rows = read_guide(DAY)["p1"]
    assert [(r.title, r.end - r.start, r.about) for r in rows] == [("Det gode program: Om tid", 3600, "Om tid."), ("Radioavisen", 180, "")]
    with pytest.raises(ValueError):
        read_guide("<html>something else</html>")


def test_stations():
    stations = DRProvider().stations("da-DK", "DK")
    assert len(stations) == len(STATIONS) == 25 and not any(fits(s) for s in stations)
    names = [n for s in stations for n in [s.name.lower(), *s.says]]
    assert len(names) == len(set(names)) and [s.name for s in stations if s.main] == ["P1", "P2", "P3", "P6 Beat", "P8 Jazz"]


def test_it_asks_for_the_right_day():
    p, asked = DRProvider(), []
    p.get = lambda address: asked.append(address) or DAY
    p.programmes(1798326000, 0, [])              # midnight in Copenhagen, 23:00 UTC the day before
    assert asked == ["https://www.dr.dk/lyd/oversigt/2026-12-27"]


def test_the_newest_recording():
    pages = {"https://www.dr.dk/lyd/p1/det-gode-program-1": html({"series": {"podcastUrl": "https://api.dr.dk/podcasts/v1/feeds/det-gode-program-3"}}),
             "https://api.dr.dk/podcasts/v1/feeds/det-gode-program-3": FEED, "https://api.dr.dk/podcasts/v1/feeds/genstart": FEED}

    def get(address):
        if address not in pages:
            e = Exception("404")
            e.response = SimpleNamespace(status_code=404)
            raise e
        return pages[address]
    p = DRProvider()
    p.get, p.series = get, {"Det gode program": SERIES["presentationUrl"]}
    assert (found := p.recordings("det gode program", "da-DK")[0]).title == "Om tid & rum" and found.url == "https://api.dr.dk/a.mp3?x=1&y=2"
    assert p.recordings("genstart", "da-DK")[0].title == "Om tid & rum" and p.recordings("ukendt", "da-DK") == []
    del pages[SERIES["presentationUrl"]]          # a browser can't read the page, and the name alone isn't the feed's
    assert p.recordings("det gode program", "da-DK") == []
    assert read_feed("<rss/>") == []


def test_when_a_recording_was_sent():
    item = '<item><title>{}</title><pubDate>{}</pubDate><enclosure url="https://api.dr.dk/{}.mp3"/></item>'
    found = read_feed(item.format("Old", "Tue, 22 Dec 2026 03:00:00 +0100", "a") + item.format("New", "Wed, 23 Dec 2026 03:00:00 +0100", "b"))
    assert [(p.title, p.start) for p in found] == [("New", 1797991200), ("Old", 1797904800)]


def test_feed_names():
    assert feed_name("Hjernekassen på P1") == "hjernekassen-pa-p1" and feed_name("  ") == ""


def test_terms_in_every_language():
    assert sorted(DRProvider.terms) == LANGS and all("vilkaar-paa-drdk" in t for t in DRProvider.terms.values())
