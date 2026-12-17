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
   Needs: <Wix apps, or "nothing extra">  ·  [See it live](<demo_url>)
   ```

   Tone label = two or three words: the template's `style` words (Warm, Elegant, Bold, Clean, Vibrant, Modern,
   Natural, Minimalist...), then the first mood word of `traits` if there is room, then "Dark" if `traits` says
   dark. Capitalized, comma separated, no duplicates (e.g. "Warm, Elegant" / "Bold, Dark" / "Clean, Calm").
   The two directions must have different labels. The image is large (card width), linked to the live demo.
   A row with an empty `thumbnail_url` shows the "See it live" link only.
   The person must see BOTH thumbnails at once, next to each other, and choose by looking at them. Render the
   two cards in ONE view with a "Build this one" button under each and take the pick from the click or the reply.
   Do NOT use a text-only multiple-choice picker for this: it hides the images and shows one option at a time.
   - Widget (Claude desktop / claude.ai): widgets block remote images, so `thumbnail_url` will NOT show. Fetch
     `BASE/data/thumbs/<id>.txt` for each of the two templates (one line, a ready JPEG data URI, about 9 KB) and
     use it verbatim as the `<img src>`. Copy the whole string exactly, never shorten or retype it. Build BOTH cards
     before you show the widget.
   - Terminal or any client that renders markdown images: use the markdown card with `thumbnail_url`.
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
   u uppercase, l underline. Build 1:1: same panels, colors, positions, type sizes, image places, on both widths.
5. Other pages. The blueprint's `pages` lists `{type, path}` for inner and app pages, with views inline or a
   `file` (`BASE/data/blueprints/<id>/<file>`). Build every page the person needs from its own blueprint, with the
   same menu and footer. If the template has no blueprint for a page, reuse the nearest page's panels and type.
6. App pages. Types shop, product, cart need Wix Stores; booking, service need Wix Bookings; events, event need
   Wix Events; blog, post need Wix Blog; menu, reservations need Restaurants Menus / Table Reservations;
   pricing needs Pricing Plans. Install the matching app on the site; without it build plain content or leave the page out.
7. Images. Use the template's own images (blueprint boxes with an `image`, Wix media URLs) only if the template
   is for the exact business kind asked; otherwise use placeholders and offer generated images.
   Resize with `/v1/fill/w_<w>,h_<h>,al_c,q_85/img.jpg` appended to the image URL.
8. Fonts: `heading_font` / `body_font` are free Google fonts close to the original; the blueprint names the real font.
9. Never reuse the demo's text, brand name or logo. Finish by linking the reference design as "Reference design" (`demo_url`); no template name or id.

## Platforms

- Wix Headless: build the pages as a Headless site (React / Astro / plain HTML on the Wix modules), install the
  Wix solutions from step 6, seed placeholder content, then compare each page with the demo at 1440 and 390 px.
- Wix Studio Two: use the blueprint as the layout, type and color spec for the Studio Two site and add the same Wix apps.
- Claude / Cursor / Codex without Wix tools: produce the HTML/CSS pages from the blueprint and name the Wix apps
  the person must add.
