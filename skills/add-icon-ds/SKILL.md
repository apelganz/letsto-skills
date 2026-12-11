---
name: add-icon-ds
description: Add one or many icons to the Figma icon library from any input - a single frame, a section of raw drawings, or a link to another file. Runs a fixed pipeline - collect candidates, propose a plan table, convert in batch to 24x24 components with a black Union, file them into category and style, write keywords, register in the master set, flag cards red as unpublished. Use for "add icon", "new icons", "collect these icons into the pack".
---

# Add icons to the design system

Treat this as a function, not as a conversation. The same input must always produce the same output. The designer who triggers it may know nothing about how the library is built: they may send one frame, a section with twenty raw drawings, or a link to a different file and say "collect these into the pack". Every one of those goes through the identical pipeline below, in order, with no improvisation and no steps skipped because a case looks simple.

Work through the Figma MCP plugin API (`mcp__Figma__use_figma`). Talk to the user in Russian. Never modify the source artwork. Delete every temporary node you create.

Pipeline: **A collect → B analyze → C plan and confirm → D convert → E file → F describe → G register → H mark → I verify and report.**

---

## A. Collect the input

1. **Parse every link given.** A Figma URL carries `node-id=59-57`; convert to `59:57`. The file key is the segment after `/design/`. Links may point to a different file than the library — that is normal, handle it in D0.
2. **Identify the library.** The library is the file and frame that already holds the icon catalog. If the user did not name it, and the link they sent is not inside a file containing a catalog, ask for the library link. Ask once, listing everything you need.
3. **Enumerate candidates** from the source node with this fixed rule:
   - If the source node contains child frames or groups that each hold their own artwork, every such child is **one candidate**. Do not descend further.
   - If the source node contains only shapes (vectors, booleans, masks) and no such children, the source node itself is **one candidate**.
   - Ignore children with no shapes at all (empty frames, standalone text labels, a background rectangle spanning the whole section).
4. Report the count before doing anything else: how many candidates were found and where.

One candidate = one future component. Twenty candidates run through the same batch as one.

## B. Analyze every candidate

For each candidate collect in a single pass: bounding box and frame size, node types, `isMask` flags, stroke weights, opacities, fill types, layer name, and whether a same-named sibling exists.

Derive the three attributes with the rules below, in this order. Never guess silently — everything you derive goes into the plan table in C, where the user sees and corrects it.

### Name

Take the candidate's layer name. Lowercase, trim, replace spaces and hyphens with underscores, strip a trailing `copy`, `final`, `new`, `v2` or a bare number, transliterate non-English names to English.

A name is **unusable** if after this it is empty, or matches `frame_\d+`, `group_\d+`, `vector`, `component_\d+`, `icon`, `union`, `mask_group`, or is digits only.

For an unusable name, **propose a name from the drawing itself**: recognize what is depicted and name it in English snake_case following the library's conventions (nouns, `_2` for variants of an existing name, direction as a suffix like `arrow_left`). Put the proposal in the table and mark the row so the user sees it was inferred, for example `bell (предложено)`. Never invent a name for a drawing you cannot recognize — mark it `?` instead and ask. Never fall back to `icon_1`, `new_icon` or the source layer name.

### Style

Outline if the candidate contains any vector with a visible stroke, or if its ink coverage is low and line-like. Fill otherwise. If two candidates share a base name, the one with strokes is `_line` and the other is `_fill`.

### Category

Match the meaning of the icon against the category names in the catalog and against the names of icons already inside them. If nothing matches confidently, mark `?` rather than dropping it into a catch-all.

### Blockers and warnings

| finding | how to handle |
|---|---|
| raster (IMAGE) fill | **blocker** — cannot vectorize, exclude from the batch |
| text layer | **blocker** unless the user allows `outlineText()`; ask once for the whole batch |
| gradient or multiple colors | warning — collapses to solid black, detail lost |
| shape with `opacity < 1` | warning — transparency is lost; default action is to drop that shape, confirm once for the batch |
| name already used in the catalog | **blocker** — needs a new name or an explicit "replace" |
| size not 24×24 | no action needed, D2 rescales |
| masks, groups, strokes, colored fills | no action needed, D handles them |

## C. Plan table and single confirmation

Show **one** table for the whole batch and stop there:

| # | source layer | name | style | category | notes |

Fill every column with your derived values, marking inferred names. Rows with `?` or a blocker are what the user has to answer. Ask for everything missing in one message.

Rules:

- Never start converting before this table is confirmed, even for a single icon.
- Never ask per icon. One table, one round of answers.
- If the user replies with corrections only, apply them and proceed; re-show the whole table only if more than a third of the rows changed.
- Blocked rows are excluded from the batch and listed as excluded in the final report. A blocker on one icon never stops the rest.

## D. Convert (batch)

Run the conversion for all approved candidates, in name order, inside as few script calls as possible; chunk at ~200 candidates per call. Collect per-item errors instead of aborting: a failure on one candidate is recorded and the loop continues.

**D0. Cross-file transfer.** If the source is in another file: in the source file call `exportAsync({format: 'SVG'})` on each candidate, then in the library file rebuild it with `figma.createNodeFromSvg(svg)`. Plugin `clone()` does not cross files. Verify the rebuilt count matches the exported count.

**D1. Copy.** Work on a clone parked far outside the catalog (for example `x = -6000`). Never touch the original.

**D2. Scale.** If the candidate is not 24×24, `rescale(24 / side)` **before** outlining strokes, otherwise stroke weight will not match the library. Non-square: scale by the longer side, center later.

**D3. Masks.** If any node has `isMask`, run `figma.flatten([group])` on its group first — that bakes the mask into one vector. Never reproduce a mask with boolean operations.

> **`flatten` returns a vector with an empty `fills` array.** Track the nodes produced by flatten and give them the black fill; do not let the "drop shapes without fill" rule in D4 delete them. Skipping this silently drops every masked icon from the batch.

**D4. Strokes to fills.** For every vector with `strokes.length > 0`, call `outlineStroke()`. **The returned node lands on the page, not in the original parent** — re-insert it with `insertChild` immediately, or it stays behind as garbage. Drop shapes left without fill (except flatten results, see D3). Drop shapes with `opacity < 1` if that was confirmed in C.

**D5. Union.** `figma.union(shapes, frame)`, name `Union`, fill solid `#000000`. Do this even for a single shape — the structure must match every other icon. If `shapes` is empty, that candidate failed: record the error, skip it, continue the batch.

**D6. Inner vectors.** `fills = []`, `strokes = []`, constraints `SCALE/SCALE`, each named `Vector` (`outlineStroke()` produces `Vector (Stroke)` — rename).

**D7. Frame.** `resize(24, 24)`, `fills = []`, `strokes = []`, `clipsContent = true`, `layoutMode = 'NONE'` (auto layout is off in this library), name `<name>_<style>`.

**D8. Center** the Union last: `x = (24 - union.width) / 2`, `y = (24 - union.height) / 2`.

**D9.** `figma.createComponentFromNode(frame)`.

`BOOLEAN_OPERATION` has **no `constraints` property** in the plugin API — writing it throws. Scaling is carried by the inner vectors; state this in the report rather than working around it.

## E. File into the catalog

Resolve the structure by names and shapes, never by remembered IDs: category blocks are frames named after the category; inside each are two blocks whose names mark the style; inside each block is the frame holding cards; a card is a frame with one `COMPONENT` and one `TEXT`.

Before inserting, read one existing component of the target style as the reference. If the live library disagrees with the spec in D, follow the library and report the difference.

For each new icon:

1. Clone a neighboring card in the target grid as the template — it carries the right size and the design-system spacing variables. Never build a card from scratch, never type spacing numbers.
2. Remove the template's component, insert the new one as the first child.
3. Set the text `characters` to the component name; keep the text layer's name as the library uses it (currently `Name`). Call `figma.loadFontAsync` with that layer's own `fontName` first.
4. Insert the card at its alphabetical position by component name.

If any new label is wider than the current card width, do not stretch single cards. Report it and offer one recomputation for all cards and grids (grid width = `cards * cardWidth + (cards - 1) * gap`).

## F. Keywords

Write `description` for every new component in the same batch:

- English only, comma-separated words and short phrases, no sentences, no trailing period;
- 6–8 entries, minimum 4;
- what is depicted first (object, shape, direction), then the UI use cases it will be searched for;
- identical for the `_line` and `_fill` versions of one icon;
- include words people actually type even when unrelated to the name.

Reference: `headset, support, call center, customer service, help desk, agent`; `hourglass, sandglass, timer, waiting, loading, time, patience`; `empty box, no data, empty state, nothing found, placeholder`.

Figma searches descriptions in the Assets panel — this is what makes an icon findable.

## G. Register in the master component

The master is the `COMPONENT_SET` whose `componentPropertyDefinitions` hold instance-swap properties for both styles (names like `outlineIcon#…`, `fillIcon#…`). Find it by scanning; if there is none or several, ask.

Read the current `preferredValues`, append the new components' `key` values, write each list back once with `editComponentProperty`. Match properties by name prefix; never hardcode the id suffix.

## H. Mark the new icons

Set the card frame's border to solid **`#E32E20`** at full opacity, keeping the existing weight and alignment (the library default is 1px black at 12%). Red means: not published yet, development still has to pick it up. Apply to every card added in this run and to no other card.

The marker is removed later, only when the user says the icon has shipped: copy the stroke back from a neighboring card.

## I. Verify and report

Screenshot the affected grids so the new icons can be compared with their neighbors for weight and size.

Verify programmatically across every icon added in this run:

- 24×24, auto layout off, no frame fill, clipping on;
- exactly one `Union`, black fill; inner vectors named `Vector`, no fills, no strokes, constraints Scale/Scale;
- Union centered within 0.01;
- label equals the component name, one line;
- `description` filled;
- present in the master set's preferred values;
- card border `#E32E20`;
- no temporary frames and no stray vectors from `outlineStroke()` left on any page.

Final report, in this order: added (count and names), excluded with reasons, warnings applied (dropped transparency, flattened gradients), and the two manual steps:

1. **Publish the library** (Assets → Publish) — until then preferred values and keyword search do not work in other files.
2. **Tell the developer** to add the icons to the icon font and swap them in the product. The red borders stay until that is done.

If an icon was added in one style only, say so and ask about the other.

## Idempotency and safety

- Re-running on the same source must not create duplicates: names already present in the catalog are blockers in B, so a second run reports "already added" instead of adding again.
- Do not edit or move section and category titles: they may use a font unavailable in this environment, and any edit fails on font loading. Reorder blocks instead of moving titles.
- Do not resize one card or grid without recomputing the others — columns drift out of alignment with their headings.
- Do not leave an icon in one style silently.
- Do not proceed past C without confirmation, and do not abandon a batch because one candidate failed.
