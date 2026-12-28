# NM Heating & Plumbing Services website

Website for NM Heating & Plumbing Services, Mallow, Co. Cork.

**Idea:** every call to a plumber is one of two things. **Too much water, or not enough heat.** The whole site runs on that: blue for water, orange for heat, and a burst pipe at the top of the page that you can actually turn off.

## The page, top to bottom

1. **Too much water? Not enough heat? Ring NM.** Copper pipes on a blue wall with a leak spraying out of a joint. Turn the brass stopcock (drag it, use the arrow keys, or press "Turn it for me") and the water dies away and the gauge drops to zero.
2. **What's it doing on you?** Problem checker. Seven water problems, seven heat problems. Each has what it usually is, what you can do right now and when to ring. Five of them have a sound you can play.
3. **You'll get used to it. That's the trouble.** Drag from night one to month five and watch a ceiling stain grow into the shape of Kerry.
4. **Cold spots? Slow to heat up?** The owner's newspaper ad, on the site: a radiator cut open that you drag from before to after the Magna Powerflush, the free boiler service, the heating health check and both phone numbers.
5. **If water runs through it, ring NM.** Seven services with "What's involved".
6. **What happens when you ring.** Four steps along a copper pipe.
7. **These two didn't forget.** Google reviews, word for word.
8. **Do you know where yours is?** Where to look for your stopcock, and a card with the emergency numbers to print and stick on the fridge.
9. **How far are you from Mallow?** Type a town, see it on the map.
10. **Fair questions.**
11. **Can't talk? Text it.** Writes a text on the visitor's own phone. Nothing is sent to or stored by the site.

## What's in it

```
index.html              the page and all the words
css/styles.css          all styles
js/config.js            phone, WhatsApp, hours, Google rating, switches (edit this one)
js/main.js              stopcock and water, problem checker, sounds, power flush, stain, map, text builder
assets/                 pictures, fonts, favicon, share image
docs/research.md        what we know about the business and where it came from
tools/stop.py           the stopcock picture and the turning handle (Blender)
tools/flush.py          the cut-open radiator, before and after (Blender)
tools/scenes.py         the rooms in the other pictures (Blender)
tools/ceiling.py        the bare ceiling
tools/stains.py         the ceiling stains, including Kerry
tools/build-preview.js  packs the site into one file: preview/nm-heating-preview.html
TODO.md                 questions for the owner and the launch checklist
```

No build step, no frameworks, no cookies. The water and the sounds are made in the browser. Sounds only play when someone presses something.

## Publishing

Settings → Pages → Deploy from a branch → pick the branch and `/ (root)`. The address is then `https://mervinilyaz.com/NM-Heating-and-Plumbing/`. Go through `TODO.md` first.

## One-file preview

```
node tools/build-preview.js
```

Fonts: Red Hat Display and Red Hat Text, SIL Open Font License, self-hosted. Room lighting for the renders: @pmndrs/assets, CC0.
