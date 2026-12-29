# Rights and declaration of generated pictures

State: 29 December 2026. This is a summary by an artist, not by a lawyer, and these rules changed several times within two years.
Open the linked page again before the game goes on sale, and let the owner decide.

## 1. What to do in every project

1. **Ask first whether generated pictures are allowed at all**: owner, publisher, shop, competition, client. Some festivals and
   publishers refuse them; learning that after a hundred pictures is expensive.
2. **Keep the origin of each picture**: prompt, references, service, model, date, price (`imagegen.py` writes it beside each file), and
   what a person or you changed afterwards. Without it nobody can fill in a shop's form truthfully a year later.
3. **Name no living artist, studio, film or game in a prompt** and give no foreign picture as a reference that the owner has no
   rights to. Describe the traits you want (edges, proportions, light, stroke). It is also the better prompt: traits can be corrected, names cannot.
4. **Look at every accepted picture for what the model brought along**: a known figure, a real brand's emblem, writing, a
   signature, a famous helmet. Search for the picture if something looks familiar.
5. **No real persons** without their consent, not as a joke either.
6. **References you send leave the computer.** Unpublished designs, private photos and names go to the service. Ask before the first order,
   and read whether the service trains on what is sent through the way you use (interface and programming access often differ).

## 2. Shops

| Shop | What was written there |
|---|---|
| Steam | The content survey asks about AI content "that ships with your game, and is consumed by players", among it artwork, sound, narrative, localisation. Efficiency tools used in development are "not the focus of this section". *Pre-generated* content is described in the survey and checked like any other content (nothing illegal or infringing). *Live-generated* content also needs a description of the guardrails. After release some answers can only be changed through support. [Steamworks, Content Survey](https://partner.steamgames.com/doc/gettingstarted/contentsurvey) |
| itch.io | Guidelines ask to "accurately tag your use of generative AI" and to avoid large amounts of generated uploads. [Quality guidelines](https://itch.io/docs/creators/quality-guidelines) |
| Google Play | The AI policy found there is about apps that generate content for users (reporting function, forbidden content). We found nothing about a declaration of finished art in games. [Policy](https://support.google.com/googleplay/android-developer/answer/14094294) |
| Epic, consoles, Apple | We found no public rule on finished generated art. That does not mean there is none: developer contracts are not public. Ask your contact |

In practice: generated concept paintings that only served as a model for something built by hand do not ship. Icons, portraits,
textures, key art and shop pictures that were generated do. If a texture was projected from a generated painting onto a model, the painting
ships, in part. We would declare it. Draft for the form, to be corrected by the owner:

> Some 2D art (icons, portraits, painted surface textures) was created with the help of image generation tools and then selected,
> corrected and edited by us. Nothing is generated while the game runs.

Only write what is true. The sentence is public on some shop pages, and players do read it.

## 3. Who owns it

- **Contract**: many services assign their rights in the output to the customer and say at the same time that others may get
  something similar. Example: [OpenAI terms](https://openai.com/policies/row-terms-of-use/). Behind a router the terms of the actual model count as well.
- **Copyright is another question.** The US Copyright Office says outputs can be protected "only where a human author has determined
  sufficient expressive elements"; arranging or modifying can count, "the mere provision of prompts" does not, and using AI as a tool
  does not take protection from the larger work. [Announcement, January 2025](https://www.copyright.gov/newsnet/2025/1060.html),
  [report](https://www.copyright.gov/ai/). Other countries decide differently.
- What follows for the work: the things the brand hangs on (logo, main character, key art) deserve real human design and
  editing, with kept intermediate steps. A name or logo may also need trademark protection, which is a question of its own.

## 4. European Union, AI Act Article 50

In force since 2 August 2026, with a transition until 2 December 2026 for marking by systems that were already on the market. Two roles:

- **Providers of image services** have to mark outputs in machine-readable form. Do not strip such marks on purpose. Whether the mark survives
  your own processing (cropping, baking into a texture) is not your aim either way.
- **Those who publish** have to disclose deep fakes: realistic pictures, sound or film that resemble something existing and could be taken for
  genuine. The Commission's guidelines of 20 July 2026 say that depictions which defy nature and cannot mislead are outside, name
  "AI-generated fictitious environments (e.g. fictitious forests and castles) in video games" as an example that is **not** a deep fake, and
  "gaming imagery involving deep fake simulations of real, existing persons" as one that is, with a lighter duty for creative works.
  [Text of the guidelines, C(2026) 5054](https://www.dirittobancario.it/wp-content/uploads/2026/07/Guidelines-European-Commission-20-July-2026.pdf),
  [questions and answers](https://digital-strategy.ec.europa.eu/en/faqs/transparency-obligations-under-article-50-ai-act).

So an invented world is mostly untouched, while a realistic sports, history or crime game with people who resemble real ones is not:
there ask a lawyer.

## 5. Unclear, for the owner to decide

- How much of a game one has to name when a generated painting was only looked at.
- What players of this genre think about it. Part of them refuse it. We have not released our game yet and cannot say from experience how
  an open sentence is received.
