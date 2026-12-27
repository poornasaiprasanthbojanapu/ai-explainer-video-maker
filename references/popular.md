# Which animated explainer styles get views

A snapshot of YouTube Shorts taken in December 2026 from a hand-picked set of science and facts channels and hashtags, not all of YouTube. Use it to help
recommend a style, never as a promise: topic, hook and channel size matter too. "Usual" is the middle value of a channel's latest Shorts (up to 48).

| Style | Best seen | Usual for a channel in this style | What that suggests |
|---|---|---|---|
| people-3d | 39.3M | 3.6M and 4.2M | Strong again and again; those videos look richer than our simple 3D people |
| map-story | 36.6M | 3.6M | Strong again and again |
| body-cutaway | 73.6M; 7.1M in Telugu, 7.1M in Hindi | 2.1M | Strong; works in Indian languages |
| color-toon | 5.4M | 1.4M | Steady, from one very well-known channel |
| black-scale | 22.7M | 0.35M | Sometimes a big hit; cheap to make |
| xray-build | 24.6M (one video) | 0.23M | One big hit, little evidence |
| mini-world | 139.3M | 0.14M (another channel than the best one) | Huge hits, very uneven |

Styles 1-7 were not measured this way, so do not say they get fewer views.

## Long explainers in English and Telugu (styles 18-30)

Seen on 27 December 2026: about 2,900 videos of 780 channels were listed by search; 32 of the most watched with clearly different looks were sampled. These are mostly
**long, wide** videos of well-known channels, so the numbers show that the look can hold people, not what a Short will get.

| Style | Best seen in this look | Language |
|---|---|---|
| gear-money | 263.0M, 160.2M | English |
| stick-maths | 187.7M | English |
| word-globe | 186.5M | English |
| history-toon | 106.4M | English |
| blob-lab | 25.0M | English |
| whiteboard | 20.3M, 17.2M | English |
| paper-docu | 18.6M | English |
| depth-dive | 14.8M | English |
| stick-comedy | 12.7M, 12.5M, 5.0M | English |
| dark-tech | 6.8M | English |
| tape-mystery | 6.4M | Telugu |
| epic-days | 5.5M | Telugu |
| quiz-show | 4.5M, 3.9M, 2.5M | Telugu, English |

## Looking again

When the user asks what is popular now, or this snapshot is over about six months old:

1. List the Shorts of 8-15 channels in the niche, and of a few hashtags, with `yt-dlp --js-runtimes node --flat-playlist -J "https://www.youtube.com/@<channel>/shorts"`.
   The list often comes without view counts; get them per video with `yt-dlp --js-runtimes node --skip-download -j <url>` (`view_count`, `duration`, `upload_date`).
2. Compare each video with the **middle value of its own channel**, not only by total views: a hit on a small channel says more about the style.
3. Leave out presenters talking to the camera, stock footage, and pure entertainment when the question is about animation.
4. With the user's yes, save the best 1-4 per style in `References/` for study only, then run `references.py` and follow "A new style" in `styles.md`.
5. Tell the user the date, how many channels you looked at, and that style alone does not explain views.
