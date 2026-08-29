# Register — design system

A paper-ledger aesthetic for the SIWES placement platform. The product is a
record of applications and placements, so the UI borrows from the register
book: ruled sheets, ink-blue text, serif headings, monospace data. Every
screen should read like an entry in an official log, not a SaaS dashboard.

---

## 1. Color

Two families only: **paper** (neutral surface) and **ink** (blue, the single
accent). Status colors are used sparingly, only on stamps.

### Paper (surfaces)

| Token | Value | Use |
|---|---|---|
| `--paper-bg` | `#FBF9F3` | Page background |
| `--paper-white` | `#FFFFFF` | Cards, entry rows, raised sheets |
| `--paper-line` | `blue-900 / 10%` (`rgba(23,42,77,0.10)`) | Hairline rules, table borders |
| `--paper-line-strong` | `blue-900 / 20%` | Section dividers, ledger borders |

### Ink (blue — the only accent)

| Token | Tailwind | Hex (approx) | Use |
|---|---|---|---|
| `--ink-950` | `blue-950` | `#172554` | Primary headings |
| `--ink-900` | `blue-900` | `#1e3a8a` | Body ink, letterhead rule |
| `--ink-700` | `blue-700` | `#1d4ed8` | Secondary status, links |
| `--ink-500` | `blue-900/50` | — | Muted labels, metadata, dates |
| `--ink-400` | `blue-900/40` | — | Faint numerals, entry counters |

**Rule:** blue is the only hue that carries meaning across the whole UI.
Amber and red appear *only* inside status stamps (see §5) — never as page
accents, buttons, or link colors.

| Status | Border / text |
|---|---|
| Approved | `border-blue-900 text-blue-900` |
| Under review | `border-blue-700 text-blue-700` |
| Pending | `border-amber-700 text-amber-700` |
| Rejected | `border-red-800 text-red-800` |

---

## 2. Typography

Three roles, never mixed within one element.

| Role | Font stack | Used for |
|---|---|---|
| **Serif** (`font-serif`) | Georgia / Times, system serif | Headings, entry titles, empty-state headline — anything that is "written," not "logged" |
| **Mono** (`font-mono`) | ui-monospace / SFMono / Menlo | Numbers, labels, dates, counters, status stamps, eyebrows — anything that is "logged," not "written" |
| **Sans** (default) | System sans | Body copy, form inputs, button labels — the only place plain reading text lives |

### Scale

| Element | Class | Notes |
|---|---|---|
| Page title | `font-serif text-4xl text-blue-950 tracking-tight` | One per page, in the letterhead |
| Section heading | `font-serif text-xl text-blue-950` | Sits on a bottom-ruled row |
| Entry title | `font-serif text-base text-blue-950` | Row-level, e.g. application title |
| Eyebrow / kicker | `font-mono text-xs tracking-[0.2em] uppercase text-blue-900/60` | Sits above the page title |
| Metadata / mono label | `font-mono text-[11px] tracking-[0.15em] uppercase text-blue-900/50` | Stat labels, table headers |
| Numerals | `font-serif text-4xl text-blue-950` for hero stats; `font-mono text-xs` for indices/counts | Serif for the "headline number," mono for supporting counts |

**Rule:** headings are always serif and always ink-950. Anything
mechanical — a count, a date, a code, an index — is always mono and
always muted (50–60% opacity of ink-900).

---

## 3. Layout primitives

### Letterhead (page header)

Every page opens with a letterhead: a 2px bottom rule in ink-900, an
uppercase mono eyebrow, a serif title, and a right-aligned mono date or
reference number.

```html
<div class="border-b-2 border-blue-900 pb-6 mb-10 flex items-end justify-between">
  <div>
    <p class="font-mono text-xs tracking-[0.2em] text-blue-900/60 uppercase mb-2">
      Eyebrow label
    </p>
    <h1 class="font-serif text-4xl text-blue-950 tracking-tight">Page title</h1>
  </div>
  <p class="font-mono text-xs text-blue-900/50 whitespace-nowrap">Meta / date</p>
</div>
```

### Ledger grid (stat summary)

Stats sit in one shared-border grid — not separate rounded cards. The
grid uses `border-t border-l`, and each cell adds `border-r border-b`,
so lines never double up.

```html
<div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 border-t border-l border-blue-900/20">
  <div class="border-r border-b border-blue-900/20 bg-white p-5">
    <p class="font-mono text-[11px] tracking-[0.15em] uppercase text-blue-900/50 mb-3">Label</p>
    <p class="font-serif text-4xl text-blue-950">04</p>
  </div>
  <!-- repeat cells -->
</div>
```

Numeric values are zero-padded (`04`, not `4`) — it's a small detail that
reads as "logged" rather than "computed."

### Ledger entries (list rows)

Rows are separated by a **dashed** rule (not solid) — dashed reads as a
tear-line between log entries. Each row carries an index number in mono.

```html
<div class="flex items-baseline justify-between mb-4 border-b border-blue-900/20 pb-2">
  <h2 class="font-serif text-xl text-blue-950">Section title</h2>
  <span class="font-mono text-[11px] tracking-wide text-blue-900/40">entries 01–05</span>
</div>

<div class="flex items-center gap-5 py-4 border-b border-dashed border-blue-900/20">
  <span class="font-mono text-xs text-blue-900/40 w-6 flex-shrink-0">01</span>
  <div class="flex-1 min-w-0">
    <p class="font-serif text-base text-blue-950 truncate">Entry title</p>
    <p class="font-mono text-xs text-blue-900/50">Entry subtitle</p>
  </div>
  <!-- stamp goes here -->
</div>
```

### Empty states

No icons-in-circles. A quiet serif headline plus one mono instruction
line, sitting above the same dashed rule the list would have used.

```html
<div class="py-16 text-center border-b border-dashed border-blue-900/20">
  <p class="font-serif text-lg text-blue-950/70">No entries recorded</p>
  <p class="font-mono text-xs text-blue-900/40 mt-2">Submitted items will be logged here.</p>
</div>
```

---

## 4. Borders, radius, elevation

- **Radius:** none. Every surface is square (`rounded-none` / omit the
  class entirely). Rounded corners break the "printed sheet" illusion.
- **Shadow:** none, ever. Depth comes from hairline borders only.
- **Border weight:** hairline (`border`, 1px) for internal rules;
  `border-dashed` for entry separators; `border-2` reserved for the
  letterhead rule only, the one place weight signals hierarchy.
- **Opacity ladder for ink borders:** `/10` faintest → `/20` standard
  rule → `/40` numerals → `/50` labels → `/60` eyebrows → solid for
  headings and the letterhead.

---

## 5. Stamps (status badges)

Status is shown as a rubber-stamp mark, not a filled pill: outlined
border, mono uppercase text, and a slight counter-rotation to suggest
it was physically stamped on.

```html
<span class="font-mono text-[10px] tracking-[0.15em] uppercase border px-2.5 py-1 -rotate-1
             border-blue-900 text-blue-900">
  approved
</span>
```

Rules:
- Border + text always share the same status color; never a filled
  background.
- Rotation is always `-rotate-1` (never varied per-instance — consistency
  matters more than "randomness" here).
- Text is always lowercase-in-markup, styled uppercase via CSS
  (`uppercase` class on sentence-case content, per copy conventions).

---

## 6. Iconography

Icons are rare and utilitarian — outline only, muted ink, small
(`w-4 h-4`), never filled or colored. They mark *what kind of thing* a
row is (a building for a company, a document for a form) — they never
carry status or decoration. When in doubt, leave the icon out and let
the mono label do the work.

```html
<Building2 class="w-4 h-4 text-blue-900/40 flex-shrink-0" stroke-width={1.5} />
```

---

## 7. Motion

Minimal. No hover-lift, no shadow transitions, no gradients sweeping in.
The only acceptable motion is a subtle background tint on hover for
interactive rows (`hover:bg-blue-900/[0.02]`) — enough to confirm
clickability, not enough to feel "appy."

---

## 8. Voice, applied to this system

- Eyebrows and stamps: lowercase content, rendered uppercase via CSS —
  keep source strings in sentence case (`"under review"`, not
  `"UNDER REVIEW"`).
- Empty states name the space plainly: *"No entries recorded"*, not
  *"Nothing here yet!"*
- Dates and counts are always real, zero-padded, and mono — never an
  icon-and-badge combo standing in for a number.

---

## 9. Do / don't

| Do | Don't |
|---|---|
| Square corners, hairline borders | Rounded cards, drop shadows |
| Serif for headings, mono for data | Sans for everything, no type hierarchy |
| Shared-border ledger grids | Separate floating stat cards |
| Dashed rules between entries | Solid card-per-row with gaps |
| Outlined, rotated status stamps | Filled colored pill badges |
| Blue as the only structural accent | Multiple accent colors across the UI |
| Zero-padded, mono numerals | Plain unstyled numbers |

---

## 10. Quick reference — class cheatsheet

```
Page bg:        bg-[#FBF9F3]
Card/row bg:    bg-white
Heading:        font-serif text-blue-950
Eyebrow/label:  font-mono uppercase tracking-[0.15em] to [0.2em] text-blue-900/50–60
Numerals:       font-mono text-blue-900/40 (index) | font-serif text-blue-950 (hero stat)
Rule (light):   border-blue-900/20
Rule (faint):   border-blue-900/10
Rule (strong):  border-b-2 border-blue-900   (letterhead only)
Entry divider:  border-b border-dashed border-blue-900/20
Stamp:          border px-2.5 py-1 -rotate-1 font-mono uppercase text-[10px] tracking-[0.15em]
Radius:         none
Shadow:         none
```