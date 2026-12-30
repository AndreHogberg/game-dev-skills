# Generating speech: requests, settings, cost, rights, shops

Contents: 1 The service · 2 The request · 3 Settings · 4 What it cost · 5 Rights in the speech · 6 What the shops want to know · 7 Paper trail

## 1 The service

We used ElevenLabs' model Eleven v4 through a router. Others were not compared, so take this as "it works", not "it is the best". What to look for in any service:
bracketed acting directions, a seed, a list of stock voices, price per character, and terms that allow sale in a game.

`scripts/speak.py` describes a service in a JSON file, so changing it needs no code. Two shapes:

```
{ "url": "https://api.elevenlabs.io/v1/text-to-speech/{voice}?output_format=mp3_44100_128",
  "headers": {"xi-api-key": "{key}"},
  "body": {"text": "{text}", "model_id": "eleven_v4", "seed": "{seed}", "voice_settings": "{settings}"},
  "key_env": "TTS_KEY", "usd_per_1000_chars": 0.08, "cap_usd": 5.0, "format": "mp3" }

{ "url": "https://YOUR-SERVICE/v1/audio/speech",
  "headers": {"Authorization": "Bearer {key}"},
  "body": {"model": "MODEL", "input": "{text}", "voice": "{voice}", "response_format": "mp3"}, ... }
```

The first follows the maker's documentation; we ourselves ran only a request of the second shape. The key comes from an environment variable that the owner sets. Never put it into
the JSON, a log, a commit or a chat.

Stock voices can be withdrawn by the maker. Keep every take, and write down the id as well as the name.

## 2 The request

`[how this person always speaks, how this line is meant] The text.`

- **Three to eight words of direction:** role, strength of the voice, mood, at most one accent, and that a *light* one. "arena master, full chest voice, firm"; "loud, hearty, clear words, light Scottish
  accent"; "tiny robot, overexcited". Every word of it is charged again with every single line.
- **The direction is the voice.** The same stock voice was a bedroom whisper with "quietly, dry, amused, slow" and an arena master with "full chest voice, firm". What single words did, measured over 80 lines:
  "at full power, booming" and "calling to a huge crowd" shout, up to an octave higher; "announcing loudly to a crowd" is strong without a shout; "addressing a crowd, full chest voice, calm, firm" is
  the ordinary level. "Dry" as a twist works at the end of a line: "at full power, booming, then dry".
- **Different second takes.** If the first take failed for its acting, change the direction for the second, not only the seed. On seven calm lines "announcing loudly to a crowd" instead of "dry humour"
  took the whispered frames from 37 to 25 %; the pitch rose by about half, so use it for the lines that failed and not for all.
- **Laughter as a tag of its own**, before or after the sentence (`Poor workmanship, that one. [laughs]`). As part of the direction it lies on top of the words: one character went from 56 to 83 % understood
  in the fight by eight new takes with a lighter accent and the laugh beside the words, for 10 cents.
- **Repeat it with every line.** Each request starts from nothing; without it the same character sounds tired in one line and cheerful in the next.
- **Describe the voice, not a noise.** "[low, gravelly voice]" works; words that could be a sound cue ("[thunder]", "[crowd]") may be performed.
- **Ask for what the voice can do.** Directions work best within the range of the voice, says the maker, and so it was: cast nearer first, direct second,
  effects third.
- **Pauses by punctuation:** full stop, ellipsis. Break tags of older models (SSML) are not understood by v3 and v4 according to the maker. Capitals mean stress.
- **Names and invented words:** try once; if wrong, say in the script file how they sound: `"names": {"Caelwyn": "Kale-win"}`. The lines and the subtitle keep the right spelling, only the voice gets the other one.
  If the voice is right and only the recogniser stumbles, tell it what it hears: `"Zib": {"heard": ["sub", "Zeb"]}`. Otherwise you buy good lines again. A name that no recogniser ever gets is hard for players too: say it less often or change it.

## 3 Settings

| Setting | Range we used | Low | High |
|---|---|---|---|
| stability | 0.25 to 0.5 | lively, different every time, more slips | calm, same again, soon flat |
| style | 0.4 to 0.9 | near the stock voice | more acting, more noise and invented sounds |

Shouting, giggling, mad characters 0.25 to 0.3 with 0.8 to 0.9; announcer and calm ones 0.4 to 0.5 with 0.4 to 0.6. Seeds make a request repeatable but only "as a best effort"
(the maker's words): keep the file, not the seed. A new take needs a new seed. Four requests at once ran without trouble; on 429 and 5xx wait 4, 8, 12 s.

## 4 What it cost

List price in December 2026: $0.08 per 1000 characters for the expressive models, $0.04 for the fast ones. **Directions are charged like text**, and with short lines they are more
than half of it.

| | characters | share |
|---|---|---|
| spoken text of 430 lines | 11,400 | |
| first take of everything, with directions | 27,900 | 67 % |
| second and third takes | 11,600 | 28 % |
| auditions | 2,100 | 5 % |
| **bill** | **41,600 = $3.33** | |

A line costs about one cent all in all. A cue that is heard too often therefore gets more takes without a second thought; what is scarce is good text. Before a sale you need a paid plan of the maker in any case:
the smallest one with a commercial licence was $6 a month in December 2026 ([prices](https://elevenlabs.io/pricing)), a first month sometimes less.

So: `cost = (characters of text + lines x characters of direction) x price x 1.5`. `check_script.py` works it out. That was 18 cents for a finished minute of speech; what
can hurt is a loop that buys everything again. Hence the limit in `speak.py`: each request is booked before it is sent, a file that exists is not bought twice, and the limit
holds across processes. Ask the owner for the sum before the first request, and report the ledger afterwards.

Our announcer needed the most attempts, most characters none or two. If a speaker needs a second take for more than a third of the lines,
change the direction or the voice instead of paying on.

## 5 Rights in the speech

Read on 29 December 2026. Read them again; keep a dated copy.

**ElevenLabs**
- Free plan: no commercial use at all, and the maker must be named. Paid plans include a commercial licence.
- What was made during a paid subscription may be used commercially without end; what was made outside one never, not even after subscribing.
- "Beta Services" are excluded from commercial use. Check that the chosen model is not marked alpha, beta or preview on that day.
- You keep the rights in the output as far as the maker is concerned; the maker takes a licence to use your content for the service. Nothing is guaranteed: the output may resemble
  something that exists.
- Forbidden, among others: other people's voices without consent, and removing marks of origin in order to hide that it is AI.
- The restrictions on games that we found concern their **music** service, which has its own terms. We found none for speech.
- Links: [may I publish](https://elevenlabs.io/docs/help-center/legal/can-i-publish-the-content-i-generate-on-the-platform),
  [terms](https://elevenlabs.io/terms-of-use), [service-specific terms](https://elevenlabs.io/service-specific-terms), [use policy](https://elevenlabs.io/use-policy),
  [beta addendum](https://elevenlabs.io/bsa), [prices](https://elevenlabs.io/pricing/api).

**Through a router or reseller.** [OpenRouter's terms](https://openrouter.ai/terms) make you responsible for checking and keeping the terms of each model. They do not say that you receive the
commercial licence that the maker ties to *its own* paid plans. **We could not clear this up.** Before selling: ask the maker in writing, or buy the final lines once more with an own paid
account. At these prices the second is cheaper than an hour of doubt; with other seeds and the same directions the character stays, but the takes have to be checked again.

**Tools.** The recogniser (Whisper) and the effects library (pedalboard, GPL-3.0) work on your machine and do not go into the game.

**Voices.** Stock voices of the service, or a person who signed that their voice may be cloned for this game. Check who owns the voice if it comes from a public library within the service:
such voices can disappear or carry conditions of their own.

## 6 What the shops want to know

| Shop | What it asks (as read in December 2026) |
|---|---|
| Steam | [Content survey](https://partner.steamgames.com/doc/gettingstarted/contentsurvey), third part. *Pre-generated*: anything made with the help of AI that ships with the game and is consumed by players; artwork, sound, narrative and localisation are named. *Live-generated*: speech made while the game runs; they want to know your guardrails. It is shown on the store page. Some answers cannot be changed after approval without support, so be right the first time. |
| itch.io | An AI disclosure on the project's edit page ([quality guidelines](https://itch.io/docs/creators/quality-guidelines)). The page says it is strictly enforced for assets, soundtracks, printed games, comics and books, where leaving it out can cost the listing. It does not threaten that for video games; those that use generated content are asked to say so in the description. Ordinary game AI (how enemies behave) is not meant. |
| Google Play | The [policy on AI-generated content](https://support.google.com/googleplay/android-developer/answer/14094294) aims at apps that generate with AI for the user. A game that merely contains finished lines is not its subject. |
| Epic, Apple, consoles | Not confirmed by us. Read their pages. |
| European Union | [Article 50 of the AI Act](https://artificialintelligenceact.eu/article/50) applies since August 2026. Marking the output by machine is the duty of the maker of the service; who publishes must disclose imitations of real people. Invented characters with stock voices are, as we read it, not that case. |

A sentence for the survey that is true and enough: *"The voices of the announcer and the characters were generated with AI speech software from texts written for this game, and selected and edited by us.
Nothing is generated while the game runs."* Change what does not fit, and claim only what you can show: if cries or laughs are recordings of people, say so; and "no voice imitates a real
person" is more than you know when the voices came from a library.

Actors' unions and some players object to generated voices. That is a decision for the owner, not for the one who builds it: say it once, early, without pushing.

## 7 Paper trail

Keep in one folder of the project: the terms as text with date, the plan and the invoice of the month in which the lines were made, `tts_spend.jsonl` (what, when bought, which voice), `voice/takes`, and
the answer given to each shop. When somebody asks in two years, nobody will remember.
