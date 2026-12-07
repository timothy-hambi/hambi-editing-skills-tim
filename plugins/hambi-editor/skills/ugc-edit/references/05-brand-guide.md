# Category 5: Brand Guide (optional)

Only run this when the user says the brand needs its Brand Guide (asked at intake), or the ticket links a Brand Hub. Not every brand needs it, so never pull one in uninvited.

## 1. Find the Brand Hub

1. **Ticket link first.** If the ticket links a Brand Hub, use it.
2. **Otherwise the Brand Guide Checklist:** `notion-fetch` the page `25a11884e3c9802ba9cac8ad34409953` (https://app.notion.com/p/soarwithus/Brand-Guide-Checklist-25a11884e3c9802ba9cac8ad34409953). It lists each client's hub under its POD toggle.
   - Use the entry under an active POD. **Never use an entry under the Archived toggle**, even if it's the only name match: ask instead.
   - If the brand appears more than once in active PODs, ask which one.
   - Flag a hub marked WIP, OFFBOARDING or NEEDS BRAND RE-ALIGNMENT in the cut sheet, and carry on with it.
3. **Not on the checklist:** search Notion for "<Brand> Brand Hub". If nothing current turns up, say so and ask whether to carry on with house UGC standards only.

## 2. Read it

`notion-fetch` the hub with `include_file_urls: true`, plus any sub-pages it links for fonts, CTAs or end cards. Download and look at every image: settings screenshots give exact values, and an unticked checkbox means that setting is off.

Also read `brand-hubs/<client>.md` in the repo (lowercase, hyphenated) if it exists. If the repo file and the Notion hub disagree, follow the repo file and list the conflict under open questions so Tim can bring them back in line.

## 3. Pull out only what a UGC edit uses

Write these into `spec.json` `brand`, and a **Brand Guide applied** block in the cut sheet:

- **Captions / overlays:** a UGC-specific font, colour or box rule. If the hub only gives HP fonts, keep TikTok-native styling for UGC and note it (UGC must look native).
- **Brand and product names:** exact spelling and casing, pronunciation notes.
- **CTA and end card:** the current version for this product and offer, with the file link.
- **Offer wording:** exact copy, T&Cs, roundels.
- **Banned visuals and words:** old packaging, competitor mentions, claims to avoid.
- **Music and SFX rules.**
- **Locale:** UK/US spelling and currency.

## 4. Apply it

The Brand Guide sits below the prompt and the ticket and above `ugc-standards.md` (see the order of authority in SKILL.md). Every place it changes a default (font, end card, banned shot removed) is listed in the cut sheet so the reviewer can see the brand was applied.

## When the answer is "no"

Use house UGC standards only, keep TikTok-native styling, and still follow anything the ticket itself says about the brand. Note "Brand Guide: not applied (per user)" in the cut sheet header.
