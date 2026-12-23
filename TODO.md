# Before this goes live

The phone number and Mallow come from public listings. Everything else needs a yes from the owner.

## Ask the owner

- [ ] **Name.** Who's behind NM? If they're happy to be named, use it. A first name beats "NM" every time.
- [ ] **Is there more than one of them?** The site says "we" throughout.
- [ ] **Services.** Listings only say "plumber". The six service cards and every line under "What's involved" are assumed from the business name. That includes full bathrooms, new boilers, flushing radiators, shower pumps, and plumbing in washing machines. Take out anything they don't do.
- [ ] **Gas.** Are they a Registered Gas Installer? If yes, put the number in `rgiNumber` in `js/config.js`. If they don't work on gas, say so in the oil or gas question.
- [ ] **Oil boilers.** Do they service and repair them?
- [ ] **Emergencies.** Do they come out at night or weekends for a burst pipe? The site tells people to ring but doesn't promise a time.
- [ ] **How far do they go?** The map shows towns up to about 30 km from Mallow. It never says they cover a town, only how far it is and to ring.
- [ ] **WhatsApp.** Is 087 681 1414 on it? If yes, add it to `whatsapp` and the button appears.
- [ ] **Hours, insurance, free quotes.** All hidden until filled in.
- [ ] **Address.** One search result gave 4 William O'Brien St, Mallow. Nothing else backed it up, so it isn't on the site.

## Lines that promise something

Keep these only if they're true:

- [ ] "If it sounds like something you can sort yourself, we'll tell you."
- [ ] "Then you'll know what's wrong and what it needs, in plain English."

## Read these over

- [ ] The advice under each of the 14 problems, and the stopcock advice. It's standard, but it goes out under their name, so they should agree with every line.
- [ ] Is the humour right for them? The jokes about Kerry, the avocado suite and the yoke under the sink can go without breaking anything.

## Would make it better

- [ ] Photos of them, the van and a few real jobs. The pictures on the site are 3D renders, not photos and not their work. They look real, so don't caption them as jobs.
- [ ] Google reviews, copied word for word. None were found.

## Launch

- [ ] `previewMode` to `false` in `js/config.js`
- [ ] Take the `robots` noindex line out of `index.html`
- [ ] If it gets its own domain, change the `mervinilyaz.com` addresses in `index.html`
- [ ] Test the text button on an iPhone and an Android
