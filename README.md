# The World in One Day — Friday 27 November 2026

[![Rank](https://make.fun/badge/news-image-20261127/feriyansyahlubis/news-image-20261127/rank.svg)](https://make.fun/c/news-image-20261127)
[![Reward](https://make.fun/badge/news-image-20261127/feriyansyahlubis/news-image-20261127/reward.svg)](https://make.fun/c/news-image-20261127)
[![News Image](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/c/news-image-20261127)

A one-page broadsheet that sums up the world's news of **Friday 27
November 2026** in a single image: 38 stories across 11 regions.

## The front page

- **Lead story — the Gulf:** a drone attack in Kuwait kills two Italian
  technicians; Italy blames drones of Iranian origin and Tehran denies any
  role. Iran says mines hit tankers and an LNG carrier in the Strait of
  Hormuz, and Houthi missiles reach Saudi ports and Riyadh.
- **Three drawn lead scenes:** the burning tanker in the Strait of Hormuz,
  the drone over the Kuwait air base, and air defence over Kyiv.
- **Ukraine:** Zelenskyy warns of a new Russian mass strike; Trump urges
  Putin to pull back all aggression across Europe; Kyiv says North Korea
  has halted missile aid to Russia.
- **Europe:** the EU summit ends early with no deal on the €45bn Ukraine
  loan, pushed to December; Spain's Pablo Hernández de Cos is chosen as
  the next ECB president.
- **World map** (108px tall, latitude range 80° to −60°) with ten numbered
  locations where the day's news happened; labels are placed so the
  Gaza/Cairo/Kuwait cluster stays readable and nothing clips the frame.
- **More of the day:** Gaza, Myanmar's rejection of the ICJ genocide
  ruling, the UN famine warning, Congo's Ebola outbreak passing 12,000
  cases, China's stock jump, Beijing's boat-bridge landing drills off
  Taiwan, CPTPP accession talks, new US tariffs, Nvidia's chip curbs,
  brands shifting $254m of orders out of Bangladesh, and more.
- **The day in UTC** timeline (seven timed items, 00:30–18:40, labels
  wrapped narrow so neighbouring columns never collide) and an **Also
  Today** strip: Niger, the Thanksgiving storms, three last-second NFL
  wins, the UK's veteran call-up, the Cairo tanker fire, and the rest.
- **Date check** in the footer: 27 November 2026 was a Friday, day 331
  of 2026.

Every story was first reported on Friday 27 November 2026 (Reuters, AP,
BBC, AFP and others). The image is drawn by hand in code — `render.py`
(Python + Pillow, no photographs) — and is deterministic: rendering twice
produces byte-identical output (sha256
`d9511a56dc220dc2572f960bf3ef7c42343fb37dca307518671b1145811a3296`,
168,874 bytes, 1024×1024).

## How it runs

`main.ts` (Node 22, standard library only) copies `entry.png` to
`/output/entry.png`, validating the PNG first: signature, IHDR header,
dimensions (≤1024×1024), size (≤1 MiB), every chunk's CRC, and a complete
chunk chain through IEND — then re-validates the written file.

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
python3 render.py   # redraw entry.png from scratch (deterministic)
```

## License

MIT — see [LICENSE](LICENSE).
