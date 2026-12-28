# <img src='https://raw.githubusercontent.com/emkay-voice/ovos-radio-provider-dr/main/icon.png' card_color='#880E4F' width='50' height='50' style='vertical-align:bottom'/> DR's radio

Danmarks Radio for
[ovos-media-provider-radio](https://github.com/emkay-voice/ovos-media-provider-radio): P1 to P8 with their programmes for the coming
week, and recordings of those that are podcasts too. Made for [Emkay](https://emkay.ai), works on any OpenVoiceOS.

To ask what is on, install [ovos-skill-radio](https://github.com/emkay-voice/ovos-skill-radio) too: the stations play without it.

This is an alpha. It is not made or approved by DR.

## Examples

- "Hvad er der på P1?", "hvad er der på P1 klokken 20?"
- "Hvornår er der Brinkmanns briks?"
- "Hvad er der i radioen i aften?"
- "Spil den seneste udgave af Genstart", "spil Genstart fra den 23. december", "spil P1 Morgen fra i går"
- "Spil P4 Fyn"

## You turn it on yourself

Install it, and then turn it on in the control panel under *Library → Radio → Providers*. It is off until you do, because there is
something to judge first:

DR's guide is public, and anybody can read it on [dr.dk/lyd](https://www.dr.dk/lyd). But that isn't the same as free to use.
[DR's terms](https://www.dr.dk/om-dr/vilkaar-paa-drdk) keep all rights to what is on its pages, also for text and data mining. So this
provider

- reads only times, titles and a line about each programme, for your own household,
- reads one page a day of the guide, at most a few times a day, and says who it is,
- keeps it on your device, and puts nothing on the net again,
- uses no key and no closed service.

Whether that is all right for you is yours to judge. We are not lawyers, and this is not legal advice. If DR would rather not have it
used like this, please open an issue.

**The recordings** come from DR's open podcast feeds, which DR's terms let you use on your own private pages. An episode often comes there
some days after it was on the radio, or never: some programmes have only old ones there, so the day an episode was sent is shown with it.

## Without the control panel

This provider is turned on in the radio's settings, `~/.config/mycroft/media_providers/radio.json`,
by its name `dr` in `accepted`. It has no other settings.

First read [DR's terms](https://www.dr.dk/om-dr/vilkaar-paa-drdk) and [You turn it on yourself](#you-turn-it-on-yourself) above.
Turning it on means you have read and accept them:

```json
{
  "accepted": ["dr"]
}
```

Make the file if it isn't there. If it is, add your line inside its `{ }` and keep the rest. If there already is
an `accepted`, add the name to its list. Restart OpenVoiceOS afterwards. Take the name out of the list to turn it off again.

## Stations

P1, P2, P3, P6 Beat and P8 Jazz are in "what is on the radio". The ten regions of P4 and P5 can be asked for by name, "P4 Fyn", and
added to the guide in the control panel. "P4" and "P5" alone are København's.

## In a browser

DR's guide can't be read by other web pages. In Emkay in a browser you can hear the stations, but the programmes come from an
Emkay Home with this provider turned on.

## Languages

The names of the programmes are Danish. DR's terms are explained in Emkay's 14 languages; everything except English and Danish is
machine translated.

## Tags

#radio #radioguide #danish #dr #emkay

## Questions and ideas

Ask or share an idea in [Store & Skills](https://github.com/orgs/emkay-voice/discussions/categories/store-skills) in Emkay's discussions – reading needs no account. Something that doesn't work goes in this repo's [issues](https://github.com/emkay-voice/ovos-radio-provider-dr/issues).

## License

Apache-2.0. Made by [emkay-voice](https://github.com/emkay-voice), maintained by Andreas Lorensen. That is the provider; the programmes and
their names are DR's.
