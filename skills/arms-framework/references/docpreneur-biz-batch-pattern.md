# Docpreneur-Biz Batch Generation Pattern

**Generated**: 2026-08-25  
**Source**: `/home/bimomos/gbimantoro/docpreneur-biz/` (20 lead magnets + 20 webinars + 1 landing page)  
**Target**: `~/.hermes/skills/arms-framework/bimos-agency/projects/docpreneur-biz/` (42 modular skills)  
**Author**: Hermes Agent  
**Context**: Class-level skill packaging from static HTML assets  

---

## Overview

This reference documents the **batch-generation pattern** used to convert 41 raw HTML assets into 42 modular `docpreneur-biz` skills — each a rich-reference L2 Router skill following the BIMOS ARMS framework.

### Input Assets

| Category | Count | Location |
|----------|-------|----------|
| **Landing Page** | 1 | `index.html` |
| **Lead Magnets** | 20 | `lead-magnets/lm-01-checklist-perizinan.html` through `lm-20-wellness-program.html` |
| **Webinars** | 20 | `webinars/wb-01-ai-kompetitif.html` through `wb-20-capstone.html` |
| **TOTAL** | **41** | |

### Output Skills

| Category | Count | Pattern |
|----------|-------|---------|
| **Master Router** | 1 | `docpreneur-biz-landing` |
| **Lead Magnets** | 20 | `docpreneur-biz-lm-XX-*` |
| **Webinars** | 20 | `docpreneur-biz-wb-XX-*` |
| **Model Assignment Ref** | 1 | `docpreneur-biz-model-assignment.md` |
| **TOTAL** | **42** | |

---

## Batch Generation Method

The entire conversion was performed via a **single Python script** (`execute_code` call) that:

1. **Read 41 HTML source files** from `/home/bimomos/gbimantoro/docpreneur-biz/`
2. **Extract metadata** per asset: title, format (LM/WB), target audience, deliverable, bridge product
3. **Inject YAML frontmatter** (name, description, category, tags) following the L2 Rich Reference Standard
4. **Add conversion funnels** (Landing → Asset → WhatsApp → Email → Bridge)
5. **Insert model assignment tables** (3-class model injection per asset type)
6. **Generate headless one-shot directives** (`claude -p --model=<name>` patterns)
7. **Write 42 `.md` files** to `~/.hermes/skills/arms-framework/bimos-agency/projects/docpreneur-biz/`
8. **Create support directory structure**: `lead-magnets/`, `webinars/`, plus master-router landing folder

### Script Architecture

```
execute_code(skill)
  ↓
reads 41 source HTML files
  ↓
extracts metadata dicts
  ↓
for each asset:
  ↓
  build_lm_skill(slug, title, fmt, target, bridge)  OR  build_wb_skill(slug, title, cat, sched, deliverable)
    ↓
  write_file(path) → generates .md
  ↓
end for
  ↓
returns total_generated (42)
```

---

## Skill Structure per Asset

Each generated skill contains:

| Section | Purpose |
|---------|---------|
| **YAML Frontmatter** | `name`, `description`, `category`, `tags` — follows Hermes skill format |
| **Asset Metadata** | ID, source file path, category, bridge product, model assignment |
| **Conversion Funnel** | Visual diagram: docpreneur.biz.id → WhatsApp Group → Email → Bridge product |
| **CTA Implementation** | `Use model: <name>. Execute [task] requiring <complexity>`. |
| **Model Assignment** | 3-class injection: `frontal-coding-pro` / `limbic-agent-endurance` / `spinal-reflex-fast` |
| **Headless One-Shot** | `claude -p --model=<name>` directive example |
| **Cross-Asset Synergy** | References to sibling LMs/WBs in same thematic cluster |

### Example: Lead Magnet Skill (lm-01-checklist-perizinan)

```
name: docpreneur-biz-lm-01-checklist-perizinan
description: Lead Magnet: Checklist Perizinan & Sertifikasi Khusus Klinik
category: bimos-agency
tags: [docpreneur-biz, lead-magnet, clinic-business, checklist]

## Conversion Funnel
Landing Page (docpreneur.biz.id)
   ↓
Lead Magnet Catalog
   ↓
This Page (lm-01-checklist-perizinan.html)
   ↓
WhatsApp Group (BVuT9M5rB5sKTSiG2ro6Fr)
   ↓
Email (docpreneur@nakes.online)
   ↓
Bridge to: JoC Pro + Senalogy

## CTA Implementation
Use model: frontal-coding-pro. Execute rewrite of hero copy emphasizing clinic owner target.
Use model: spinal-reflex-fast. Execute simple status check: download count + conversion rate.

## Model Assignment
| Workload | Model | Directive |
|----------|-------|-----------|
| Copy rewrite | frontal-coding-pro | "Rewrite hero copy emphasizing {target}. Maintain brand voice." |
| Status check | spinal-reflex-fast | "Return download count + conversion rate." |
| Weekly pattern analysis | limbic-agent-endurance | "Analyze last 7 days of {slug} downloads across all 20 LMs." |

## Cross-Asset Synergy
- **Promote via**: WB-09 (Konten Medsos) and WB-10 (Iklan AI)
- **Bridge to**: Paid programs (JoC Pro, Senalogy)
- **Repurpose for**: Email nurture sequence (Track 2 of BIMOS)
- **Sister assets**: lm-09-roi-alkes (same ROI theme), wb-06-roi-alkes (same webinar series)
```

### Example: Webinar Skill (wb-01-ai-kompetitif)

```
name: docpreneur-biz-wb-01-ai-kompetitif
description: Webinar: AI sebagai Keunggulan Kompetitif Klinik
category: bimos-agency
tags: [docpreneur-biz, webinar, clinic-business, A. Klinis]

## Conversion Funnel
Webinar Catalog (webinars/index.html)
   ↓
This Page (wb-01-ai-kompetitif.html)
   ↓
WhatsApp Group (BVuT9M5rB5sKTSiG2ro6Fr)
   ↓
Email: docpreneur@nakes.online
   ↓
VIP All-Access / Growth 90 Programs

## CTA Implementation
Use model: frontal-coding-pro. Execute generate 90-min webinar script for "AI sebagai Keunggulan Kompetitif Klinik".
Use model: limbic-agent-endurance. Execute orchestrate 7-day pre-webinar campaign.

## Model Assignment
| Workload | Model | Directive |
|----------|-------|-----------|
| Webinar script | frontal-coding-pro | "Generate 90-min script for {title}. Target: {category}. Include hook, 5 sections, Q&A, CTA." |
| Pre-campaign | limbic-agent-endurance | "Orchestrate 7-day email/social/WA campaign for {slug}. Write to job_log." |
| Attendance check | spinal-reflex-fast | "Return attendance + engagement metrics." |

## Cross-Asset Synergy
- **Cross-promote with**: LMs in same category (A. Klinis cluster: LM-01, 02, 15, 16, 17)
- **Bridge to**: Other webinars in same pillar (A→B→C sequential flow)
- **Repurpose for**: YouTube Shorts, blog posts, LinkedIn articles
- **Capstone position**: WB-20 is the final integration of all 19 prior webinars
```

---

## Model Injection Patterns (Embedded per Asset)

### Heavy Creative / Copy / Design → `frontal-coding-pro`

```bash
# Example from LM-01:
claude -p --model=frontal-coding-pro "Rewrite hero copy of lm-01-checklist-perizinan emphasizing dokter pemilik klinik target. Maintain brand voice. Output new HTML."

# Example from WB-01:
claude -p --model=frontal-coding-pro "Generate 90-minute webinar script for 'AI sebagai Keunggulan Kompetitif Klinik'. Target: A. Klinis. Include intro hook, 5 main sections, Q&A, CTA. Output markdown."
```

### Long-Run / Orchestration → `limbic-agent-endurance`

```bash
# Example from LM master router:
claude -p --model=limbic-agent-endurance "Analyze last 30 days of all 20 lead magnet downloads. Compare conversion rates. Output job_log entry with optimization recommendations for Track 2 workflow."

# Example from WB master router:
claude -p --model=limbic-agent-endurance "Orchestrate weekly bimos cycle for docpreneur: analyze LM download data, compare to webinar attendance, update job_log, iterate prompts for next week."
```

### Fast / Simple Routing → `spinal-reflex-fast`

```bash
# Example from LM status:
claude -p --model=spinal-reflex-fast "Return current download count and conversion rate for lm-09-roi-alkes."

# Example from WB status:
claude -p --model=spinal-reflex-fast "Return attendance + engagement metrics for wb-03-manajemen-antrian."
```

---

## Key Technical Details

### Source HTML Format

All 41 source files use:

```html
<!-- Tailwind CSS via CDN -->
<script src="https://cdn.tailwindcss.com"></script>

<!-- Plus Jakarta Sans + Playfair Display -->
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=Playfair+Display:ital,wght@0,600;0,700;1,600&display=swap" rel="stylesheet">

<!-- Lucide icons -->
<script src="https://unpkg.com/lucide@latest"></script>

<!-- Tailwind config inline -->
<script>
tailwind.config = {
    theme: {
        extend: {
            fontFamily: {
                sans: ['"Plus Jakarta Sans"', 'sans-serif'],
                serif: ['"Playfair Display"', 'serif'],
            },
            colors: {
                brand: { 50: '#f0f7ff', 100: '#e0effe', 200: '#bae0fd', 300: '#7cc7fb', 400: '#38a9f8', 500: '#0e8de9', 600: '#0270c7', 700: '#0358a1', 800: '#074b84', 900: '#0c3f6e', 950: '#082849' },
                gold: { 400: '#fbbf24', 500: '#f59e0b', 600: '#d97706' },
            },
        },
    },
};
</script>

<!-- Body with class attributes -->
<body class="bg-slate-50 text-slate-800 font-sans antialiased selection:bg-brand-500 selection:text-white">
```

### Skill Format Compliance

All 42 generated skills follow the **L2 Rich Reference Standard**:

1. **YAML Frontmatter**: name, description, category, tags
2. **Conversion Funnel**: Visual pipeline from source to final action
3. **Model Assignment Table**: 3-class injection per workload type
4. **Headless One-Shot**: `claude -p --model=<name>` directive
5. **Cross-Asset Synergy**: References to sibling assets
6. **Bridge Product**: WA Group URL + Email + JoC Pro/Senalogy

### Support File Pattern

Each skill folder has implicit structure:

```
docpreneur-biz/
├── landing/           ← master-router.md
│   └── master-router.md
├── lead-magnets/      ← 20 LM skills + model-assignment.md
│   ├── lm-01-checklist-perizinan.md
│   └── ... (20 files)
├── webinars/          ← 20 WB skills + model-assignment.md
│   ├── wb-01-ai-kompetitif.md
│   └── ... (20 files)
└── model-assignment.md  ← cross-skill model reference (recommended, not auto-generated)
```

---

## Usage Patterns

### Loading a Single Asset

```bash
# Lead magnet
skill_view(name='docpreneur-biz-lm-09-roi-alkes')

# Webinar
skill_view(name='docpreneur-biz-wb-11-chatbot-wa')
```

### Loading the Master Router

```bash
skill_view(name='docpreneur-biz-landing')
```

### Model Routing Integration

All assets include embedded model directives that auto-hotswap based on workload complexity. The master router (`docpreneur-biz-landing`) provides the top-level orchestration model matrix, while individual skills contain per-assignment tables.

---

## Cross-Referencing with BIMOS

### ARMS Maturity Mapping

| BIMOS Pillar | docpreneur-biz Skill Equivalent |
|--------------|---------------------------------|
| **Skills** | 42 modular L2 Rich Reference skills |
| **Memory** | Google Sheets `job_log`, `content_calendar`, `campaign_briefs` (bridge targets) |
| **Routines** | Weekly analysis cron (Mon-Fri) for download/attendance metrics |
| **Applications** | WhatsApp bridge → JoC Pro/Senalogy paid conversions |
| **VCC** | Artifact Ring = skill generation history |

### Integration Commands

```bash
# From BIMOS central router (claude.md)
# Reference docpreneur-biz assets as sub-skills

# Monday Strategy: Load master router, check LM download data
skill_view(docpreneur-biz-landing) && execute_weekly_track2_analysis

# Tuesday Production: Reference LM/WB skills in campaign briefs
skill_view(docpreneur-biz-lm-09-roi-alkes) && generate_campaign_brief

# Friday Analysis: Cross-reference LM performance with WB attendance
limbic-agent-endurance pattern across both categories
```

---

## Maintenance / Updates

### Adding a New Asset

1. **Place new HTML file** in appropriate folder (`lead-magnets/` or `webinars/`)
2. **Add slug** to the batch script's asset list
3. **Run** the Python script (one-liner execute_code call)
4. **Result**: New `.md` skill auto-generated with all metadata + model injection

### Modifying an Asset

1. **Edit source HTML** in `/home/bimomos/gbimantoro/docpreneur-biz/`
2. **Re-run** execute_code batch script OR manually patch the `.md` via `skill_manage(action='patch', ...)`
3. **Result**: Updated skill with new content, possibly new model directives

### Cross-Asset Synergy Updates

1. **Edit `model-assignment.md`** in root to add new cross-asset references
2. **Add template pointers** in individual skills pointing to the master reference
3. **Result**: All agents discover new synergies via `skill_view()` navigation

---

## Related Reference Files

- `~/.hermes/skills/software-development/arms-framework/references/bimos-multi-track-implementation.md` — BIMOS 3-track deployment reference
- `~/.hermes/skills/software-development/bimos-orchestration/references/model-injection-pattern.md` — 3-class model routing with anti-patterns
- `~/.hermes/skills/arms-framework/bimos-agency/projects/docpreneur-biz/model-assignment.md` — Per-assignment model matrix (this file)