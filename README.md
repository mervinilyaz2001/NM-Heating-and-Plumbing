# NM Heating & Plumbing Services website

Website for NM Heating & Plumbing Services, Mallow, Co. Cork.

**Idea:** nobody rings a plumber about "a heating fault". They ring about a noise. So the site asks the question everyone asks at eleven at night: **"What's that noise?"** Visitors pick the noise their house is making (drip, glug, bang, rumble, hiss, click, or nothing at all), hear it, and find out what's usually behind it, what to do tonight and when to ring.

**Look:** one house, one night. Dark rooms lit by the hall lamp and the moon, then a quiet bath in the morning. The pictures are 3D renders made to look like photographs. Red and blue are the only colours, the same as on the taps.

## The page, top to bottom

1. **What's that noise?** A chrome tap dripping into a basin at night. "Turn off the tap" doesn't work, and gets less hopeful each time you press it, until it gives you the phone number.
2. **Go on, do the noise.** Seven noises, each with its own room and sound. The line along the bottom is drawn live from the sound, so "Nothing" is a flat line.
3. **You'll get used to it. That's the trouble.** Night one to month five, with a ceiling stain that ends up the shape of Kerry.
4. **Some jobs don't make a sound.** Services: boiler service, new boiler, radiators, hot water, bathrooms, taps and toilets, burst pipes.
5. **What happens when you ring.** Four steps.
6. **Are you within earshot?** Map of the places around Mallow, to scale.
7. **Things people ask.**
8. **Can't talk? Text us the noise.** Writes a text on the visitor's own phone. Nothing is sent to or stored by the site.
9. **Listen to that.** Morning, a bath and no noise.

## What's in it

```
index.html              the page and all the words
css/styles.css          all styles
js/config.js            phone, WhatsApp, hours, switches (edit this one)
js/main.js              sounds, noise picker, sound wave, map, text builder
assets/                 pictures, fonts, favicon, share image
docs/research.md        what we know about the business and where it came from
tools/scenes.py         the rooms behind the pictures (Blender)
tools/drop.py           the falling drop at the top of the page
tools/stains.py         the ceiling stains, including Kerry
tools/build-preview.js  packs the site into one file: preview/nm-heating-preview.html
TODO.md                 questions for the owner and the launch checklist
```

No build step, no frameworks, no cookies. The sounds are made in the browser, so there are no audio files. They only play when someone presses something.

## Publishing

Settings → Pages → Deploy from a branch → pick the branch and `/ (root)`. The address is then `https://mervinilyaz.com/NM-Heating-and-Plumbing/`. Go through `TODO.md` first.

## One-file preview

```
node tools/build-preview.js
```

Fonts: Libre Caslon Condensed and Libre Franklin, both SIL Open Font License, self-hosted. Room lighting for the renders: @pmndrs/assets, CC0.
