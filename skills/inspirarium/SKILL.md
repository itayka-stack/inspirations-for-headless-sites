---
name: inspirarium
description: Design a website for a business from a real Wix Harmony template, copied 1:1 from its measured blueprint (home, inner and app pages). Use for Wix Headless, Wix Studio Two or any AI coding tool when the user asks for a website, a design starting point, or template inspiration.
---

# Inspirarium

Design a website from a real Wix Harmony template, copied 1:1 and filled with the person's own business.

Base URL (BASE): https://raw.githubusercontent.com/itayka-stack/inspirations-for-headless-sites/main/
(the catalog is Wix templates only; no usage, performance or business data)

## Steps

1. Brief. Get the business kind, name, city and the pages the person needs (e.g. shop, booking, blog).
   Then list the Wix apps the REQUEST needs (the "app list", see step 6). Derive it from what the business is and
   does, not from the template: a photographer, artist, architect or any creative showing work needs Wix Portfolio;
   a contact or inquiry form needs Wix Forms; and so on. Keep this list; it decides the apps in steps 3 and 6.
2. Find templates. Fetch `BASE/data/index.json` (about 230 KB, one row per template). Filter by `business_type`,
   `good_for`, `style` and `wix_apps`, prefer `has_blueprint: true` and templates whose `pages` cover the
   pages needed. Do not fetch `data/catalog.json` (5 MB) to choose.
3. Offer TWO directions, each ONE template (never a blend), and let the person SEE them before they pick.
   What the person cares about is how their website would look, so the picture is the card, not the name.
   NEVER show the template name, id or slug to the person (use them only internally to fetch the blueprint).
   Each direction is ONE card in exactly this format, the two cards side by side (widget or cards in Claude
   desktop / claude.ai) or one after the other (terminal), no other text per card:

   ```
   **Direction 1: <Tone label>**
   [![How your site would look](<thumbnail_url>)](<demo_url>)
   <One plain sentence on the look: colors in words, type feel, hero, density. No hex codes, no font names.>
   Needs: <the app list from step 1, plus any app the template itself needs (`wix_apps`); "nothing extra" only if both are empty>  ·  [See it live](<demo_url>)
   ```

   Tone label = two or three words: the template's `style` words (Warm, Elegant, Bold, Clean, Vibrant, Modern,
   Natural, Minimalist...), then the first mood word of `traits` if there is room, then "Dark" if `traits` says
   dark. Capitalized, comma separated, no duplicates (e.g. "Warm, Elegant" / "Bold, Dark" / "Clean, Calm").
   The two directions must have different labels. The image is large (card width), linked to the live demo.
   A row with an empty `thumbnail_url` shows the "See it live" link only.
   The person must see BOTH thumbnails at once, next to each other, and choose by looking at them. Render the
   two cards in ONE view with a "Build this one" button under each and take the pick from the click or the reply.
   Do NOT use a text-only multiple-choice picker for this: it hides the images and shows one option at a time.
   - Widget: if you have a tool that shows a widget (Claude desktop, Claude Code in the desktop app, claude.ai),
     call it; writing the cards as text is not showing them. Widgets block remote images, so the widget loads each
     thumbnail itself: give each card `<img data-id="<id>" alt="How your site would look">` and end the widget
     with this script, unchanged:
     `<script>document.querySelectorAll('img[data-id]').forEach(async i=>{try{const r=await fetch('https://cdn.jsdelivr.net/gh/itayka-stack/inspirations-for-headless-sites@main/data/thumbs/'+i.dataset.id+'.txt');i.src=(await r.text()).trim()}catch(e){}})</script>`
     Never type an image address or image data yourself: a retyped one is wrong. Each "Build this one" button
     sends "Build direction 1" or "Build direction 2" (sendPrompt where the widget has it).
   - No widget tool (a terminal, Cursor, Codex): use the markdown card, with `thumbnail_url` copied from the row
     by code (print the two rows), never typed from memory.
   - If an image still does not render, print the two markdown cards with their "See it live" links.
   Offer a third choice, "None, design it from scratch" (build with your own design), as a plain line under the cards.
   Wait for the pick; build nothing before it.
   Once the person has picked, confirm it in one line and give them a way to start from that template themselves:
   the live design (`demo_url`, as "See it live") and "Use this template in Wix"
   (`https://www.wix.com/website-template/view/html/<id>`, built from the row's `id`), then build as below.
   Keep the template name and id out of the visible link text.
4. Fetch `BASE/data/blueprints/<id>.json`. It is the real design of the template home page at 1440 px
   (`desktop`) and 390 px (`phone`): every panel (`boxes`) and text block (`texts`) with position, size and
   style in page pixels from the top-left; `text_columns` / `box_columns` name each row's values. A text row
   has a character count, never words: write your own copy of about that length. `flags`: i italic,
   u uppercase, l underline. Build 1:1: same panels, colors, positions, type sizes, image and video places, on both widths.
5. Other pages. The blueprint's `pages` lists `{type, path}` for inner and app pages, with views inline or a
   `file` (`BASE/data/blueprints/<id>/<file>`). Build every page the person needs from its own blueprint, with the
   same menu and footer. If the template has no blueprint for a page, reuse the nearest page's panels and type.
6. Wix apps. The apps come from the person's request (the app list from step 1), plus the template's `wix_apps`.
   An empty `wix_apps` never means the site needs no apps. Map features to apps:
   - shop, product, cart, checkout: Wix Stores
   - booking, service, appointments, classes: Wix Bookings
   - events, event, tickets: Wix Events
   - blog, post, journal, news: Wix Blog
   - portfolio, gallery of projects or work (photographers, artists, designers, architects, agencies, studios): Wix Portfolio
   - menu, reservations: Restaurants Menus / Table Reservations
   - pricing, memberships, plans: Pricing Plans
   - contact, inquiry, quote or signup forms: Wix Forms
   - login, member areas: Wix Members; donations: Wix Donations; content collections: Wix CMS
   Content that a solution owns (projects, products, posts, services, events, plans) lives in Wix, not in the HTML:
   install the app, create placeholder content in it, and make the pages read it. Pages with that content written
   into them are a mock, not the site. A form that must work uses Wix Forms, not a placeholder form: create the
   form in Wix Forms with the template form's fields (same labels, order, required marks and button text), render
   its fields from the form schema in the template's look, submit through Wix Forms, and check that a visitor can
   load it before you finish.
   Without the app (no Wix tools), build plain pages and name the missing apps to the person.
7. Images and video. Use the template's own images (blueprint boxes with an `image`, Wix media URLs) only if the template
   is for the exact business kind asked; otherwise use placeholders and offer generated images.
   Resize with `/v1/fill/w_<w>,h_<h>,al_c,q_85/img.jpg` appended to the image URL.
   Video stays video. A box with `kind` "video" (in any view, desktop or phone, on any page) is a moving video in
   the template. Build it as `<video autoplay muted loop playsinline poster=...>` filling that box (object-fit: cover),
   never as a still image, and keep the `<video>` element when you put the person's content in.
   Make a new clip in the template video's tone and voice. Open the demo (`demo_url`), find that `<video>` and
   look at a few of its frames. Write a short video brief: subject and setting, palette, light, camera (locked-off,
   slow push, handheld), what moves and how fast, people or none, on-screen text (none), length, seamless loop.
   Keep the tone and change the subject to the person's business. Generate the clip from the brief with the video
   model the person's tools offer (text-to-video, or image-to-video from a still made from the same brief), at the
   box's aspect ratio, silent, 8 to 15 s for a background. Upload it to the site's Wix Media (UploadImageToWixSite
   with the clip's URL) and use that file as the source; the poster is its first frame. Show the person the brief
   with the result. Check that the text over the clip still reads at 1440 and 390 px; move the phone crop
   (`object-position`) if the subject sits behind it. With no video model, give the person the brief, use their clip or a stock clip that matches it
   (the template's own clip only when the template is for the exact business kind), and keep the `<video>`.
   A clip twice as tall as its box (picture on top, black-and-white mask below) is a transparent animated mark:
   make a square looping animation on the section's background colour instead. Never swap a video for a photo.
8. Fonts: `heading_font` / `body_font` are free Google fonts close to the original; the blueprint names the real font.
9. Never reuse the demo's text, brand name or logo. Finish by linking the reference design as "Reference design" (`demo_url`); no template name or id.

## Platforms

- Wix Headless: when the app list (step 6) is not empty, use StartHeadlessBuild, not StartDeployWebsite. Create the
  site with the apps in the provision call's `seedOptions` (STORES, BLOG, BOOKINGS, EVENTS, PORTFOLIO, PRICING_PLANS);
  install the other apps (Forms, Members...) with the apps installer. Seed placeholder content in Wix, write the pages
  (React / Astro / plain HTML) so they read it through the Wix modules, upload, then compare each page with the demo
  at 1440 and 390 px (every video section of the demo must still play as a video). Plain StartDeployWebsite is only for sites that need no Wix app. Before the final message,
  check that every app on the "Needs" line is installed on the site and tell the person any that is not.
- Wix Studio Two: use the blueprint as the layout, type and color spec for the Studio Two site and add the same Wix apps.
- Claude / Cursor / Codex without Wix tools: produce the HTML/CSS pages from the blueprint and name the Wix apps
  the person must add.
