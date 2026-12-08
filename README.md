<p align="center">
  <a href="https://www.oria.one/">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="assets/brand/wordmark-dark.svg">
      <img alt="Oria" src="assets/brand/wordmark-light.svg" width="270">
    </picture>
  </a>
</p>

<h1 align="center">Oria - PowerPoint Slide Size Claude Skills</h1>

<p align="center">Inspect native PowerPoint slide dimensions and check how slide objects fit a target canvas with open-source Claude skills from <a href="https://www.oria.one/">Oria</a>.</p>

<p align="center"><a href="#workflow-preview">Workflow preview</a> · <a href="#quick-start">Quick start</a> · <a href="#related-oria-repositories">Related repositories</a> · <a href="#license">License</a></p>

<p align="center">
  <a href="https://www.oria.one/"><img alt="Oria" src="https://img.shields.io/badge/Oria-1e54cc"></a>
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-16a34a"></a>
  <a href="https://agentskills.io/"><img alt="Agent Skills" src="https://img.shields.io/badge/Agent_Skills-SKILL.md-6b7280"></a>
</p>

## Workflow preview

<p align="center"><img src="assets/features/skill-comparison.gif" width="1280" height="640" alt="PowerPoint slide size comparison with a synthetic 16:9 dispatch deck, a modeled 4:3 clipping risk, and an illustrative slide brief for Oria"></p>

| Capability | Without <a href="https://www.oria.one/">Oria</a> | With <a href="https://www.oria.one/">Oria</a> |
| --- | :---: | :---: |
| Read native PPTX slide size, aspect ratio, and direct object boxes | ✅ | ✅ |
| Check which inventoried boxes cross a target canvas under geometric fit or fill | ✅ | ✅ |
| Preview a designed deck through the Oria connector for Claude or ChatGPT | ❌ | ✅ |
| Export an editable PowerPoint file through the Oria connector | ❌ | ✅ |
| Redesign one slide at a time with the Oria desktop PowerPoint add-in | ❌ | ✅ |

Use the local skills to inventory a PowerPoint deck and review potential clipping under a proposed slide size. Use the separately installed Oria connector to design slides from your reviewed brief and export an editable PowerPoint file. [Connect Oria](https://www.oria.one/resources/install-oria-in-claude-and-chatgpt)

**Without the skill.** Check the source slide size in PowerPoint. Record the target dimensions and measure the objects near each edge, then review them in a resized copy.

**Subscription.** The local scripts are free under MIT. Oria Starter is $19 a month with 60 tokens, Professional is $59 with 200 tokens, and Team is $399 with 1,200 shared tokens for up to 50 accounts. Prices exclude VAT. The 7-day Starter and Professional trial requires a payment method.

**Connected source.** The local skills read a PPTX and its JSON inventory. Install the Oria connector or PowerPoint add-in separately for slide design.

## Overview

Two offline Claude skills help you review PowerPoint slide sizes and resize risks. Each includes a Python 3.9+ standard-library script, a synthetic example, and exact-output evals.

- [Slide size inventory](skills/slide-size-inventory/SKILL.md) reads the exact canvas and direct slide-object bounds from a `.pptx` in presentation order.
- [Slide resize preflight](skills/slide-resize-preflight/SKILL.md) models centered fit or fill and reports projected boxes crossing the target edges. Review unassessed objects in PowerPoint.

The deck stays unchanged. [Microsoft presentation structure](https://learn.microsoft.com/en-us/office/open-xml/presentation/working-with-presentations)

## Quick start

### Inspect a deck and preflight a 4:3 target

Run both scripts from the repository root with Python 3.9 or newer.

```sh
python3 skills/slide-size-inventory/scripts/inventory_pptx.py examples/widescreen-brief.pptx > slide-inventory.json
python3 skills/slide-resize-preflight/scripts/check_resize.py slide-inventory.json --width 10 --height 7.5 --unit in --mode fill
```

The synthetic deck is 16:9, about 13.333 × 7.5 inches. At 10 × 7.5 inches (4:3), centered fill places the Handoff note 0.917 inches beyond the left edge. With `--mode fit`, all four direct object boxes stay within the target. [Deck](examples/widescreen-brief.pptx) · [Inventory](examples/widescreen-inventory.json) · [Fill report](examples/resize-preflight.md) · [Fit report](examples/resize-fit.md)

### Run the installed audit

After installing the plugin, open Claude Code with the [example inputs](examples/README.md) in the working folder.

> Use slide-size-inventory to read the exact size and direct boxes from widescreen-brief.pptx.

> Use slide-resize-preflight on widescreen-inventory.json with a 10 × 7.5-inch target and centered fill. Show the crossing boxes.

Inspect the objects flagged by the report in PowerPoint. [Installed Claude Code run records](tests/README.md)

## Install

### Install from an extracted copy

Download or clone this repository. Add the extracted folder as a marketplace and install the plugin. The two example prompts were verified in Claude Code 2.1.316 using an isolated local plugin load.

```sh
claude plugin marketplace add "/absolute/path/to/extracted-repository"
claude plugin install oria-powerpoint-slide-size@oria-powerpoint-slide-size-skills
```

### Install from GitHub

Enter these commands at the Claude Code prompt to install both skills from this repository.

```text
/plugin marketplace add ArsenOria/oria-powerpoint-slide-size-skills
/plugin install oria-powerpoint-slide-size@oria-powerpoint-slide-size-skills
```

**Portable skill package.** For a client that accepts individual skills, zip one folder under `skills/` with the repository's LICENSE and NOTICE. Keep each `SKILL.md`, `scripts/`, and `references/` together. The commands require Python 3.9 or newer.

<details>
<summary>Update the skills</summary>

Refresh the marketplace after downloading changes and rerun the quick start to check that the examples match the installed version.

```sh
claude plugin marketplace update oria-powerpoint-slide-size-skills
```

</details>

## Skills

| Skill | Ask Claude | What you get |
| --- | --- | --- |
| [Slide size inventory](skills/slide-size-inventory/SKILL.md) | Read the PowerPoint slide size and direct object bounds from this deck. | JSON with exact dimensions, aspect ratio, slide order, boxes and coverage notes. |
| [Slide resize preflight](skills/slide-resize-preflight/SKILL.md) | Which boxes could cross a 4:3 target after centered fill? | Markdown with projected crossings, distances, source status, and unassessed objects. |

## What to export

| Task | Report or file |
| --- | --- |
| Inventory slide size and objects | [Local PowerPoint deck (.pptx)](examples/widescreen-brief.pptx) |
| Check a proposed canvas | [Slide size inventory (JSON)](examples/widescreen-inventory.json) |

Keep the `.pptx` on disk and run the local inventory first. Use the target width, height, and units supplied by the venue, template, or print specifications.

## On your own or with <a href="https://www.oria.one/">Oria</a>

**Local files.** Run the inventory and preflight locally. Use Design → Slide Size in PowerPoint on a copy of the presentation, then review the flagged objects in the actual slides.

**Oria connector.** Install the official Oria connector in Claude or ChatGPT and share the relevant reviewed content and layout priorities. Check the preview and request editable PowerPoint export. To redesign a slide in an existing deck, use the separate desktop PowerPoint add-in. [Oria connection FAQ](https://www.oria.one/docs/connect/faq)

### Connect <a href="https://www.oria.one/">Oria</a>

1. Install the official connector for your chat client or install the PowerPoint add-in. [Claude](https://www.oria.one/docs/connect/claude) · [ChatGPT](https://www.oria.one/docs/connect/chatgpt) · [PowerPoint](https://www.oria.one/docs/connect/powerpoint)
2. Sign in with an eligible Oria account. Check the plan and token balance before requesting designs. [Billing and usage](https://www.oria.one/docs/billing/overview)
3. Share the relevant reviewed brief. Check the preview and request editable PowerPoint export through the connector.

## Trust

The bundled scripts read the named `.pptx` and JSON locally and make no network calls. The example deck is synthetic. Share material you are authorized to send when you use Oria’s hosted workflow. Oria says Starter may retain presentation content for history and reuse. It documents different retention terms for Professional, Team, and Enterprise. [Oria data storage](https://www.oria.one/docs/security/data-storage)

See the [security policy](.github/SECURITY.md).

## Limits

The inventory covers directly positioned, axis-aligned slide objects. Review inherited placeholders, slide masters, groups, rotated elements, effects, and text reflow in PowerPoint. The preflight uses one modeled scale and a centered translation. Confirm the result after resizing a copy in PowerPoint. [Model scope](skills/slide-resize-preflight/references/resize-model.md) · [Microsoft slide size guide](https://support.microsoft.com/en-us/powerpoint/change-the-size-of-your-powerpoint-slides)

The Oria PowerPoint web add-in inserts the selected design as a picture. Use a supported Microsoft 365 desktop version to work with editable elements in PowerPoint. The separately installed Claude and ChatGPT connectors can export an editable PowerPoint file. [Oria connection FAQ](https://www.oria.one/docs/connect/faq)

## FAQ

<details>
<summary>What are the standard and widescreen PowerPoint slide sizes?</summary>

Standard 4:3 is 10 × 7.5 inches. Widescreen 16:9 is about 13.333 × 7.5 inches. On-screen Show 16:9 is also 16:9 and measures 10 × 5.625 inches. Check the deck’s physical dimensions before specifying a target. [Microsoft slide size guide](https://support.microsoft.com/en-us/powerpoint/change-the-size-of-your-powerpoint-slides)

</details>

<details>
<summary>Where do I change slide size in PowerPoint?</summary>

On the Design tab, open Slide Size and select Standard, Widescreen, or Custom Slide Size. Review the scaling options if PowerPoint displays them. Apply the change to a copy and check the affected slides. [Microsoft slide size guide](https://support.microsoft.com/en-us/powerpoint/change-the-size-of-your-powerpoint-slides)

</details>

<details>
<summary>How are fit and fill calculated in the report?</summary>

Centered fit chooses the smaller of the target-to-source width and height ratios. Centered fill chooses the larger ratio. Both scale uniformly and center the result. PowerPoint applies its own resize behavior. [Model details](skills/slide-resize-preflight/references/resize-model.md)

</details>

<details>
<summary>What does an unassessed object mean?</summary>

The tool lacks a directly usable axis-aligned box for the object. Inspect the reason and review its rendered position and size in PowerPoint. Common cases include groups, placeholders, and rotations. [Coverage details](skills/slide-size-inventory/references/inventory.md)

</details>

<details>
<summary>How can I use Oria after reviewing the resize risks?</summary>

Share the reviewed content and layout priorities through the official Oria connector in Claude or ChatGPT to preview designs and request editable export. The separate desktop PowerPoint add-in can redesign existing slides. [Oria connection FAQ](https://www.oria.one/docs/connect/faq)

</details>

## Sponsor <a href="https://www.oria.one/">Oria</a>

Use or share the skills under MIT, or open an issue with synthetic inputs if you find a problem. For hosted slide design and PowerPoint export, see [Oria](https://www.oria.one/).

## Contributing

Include a small synthetic `.pptx` or inventory, the target dimensions and model, and the expected and observed behavior. Run the [offline tests](tests/README.md) before opening a pull request.

[Contribution guide](.github/CONTRIBUTING.md) · [Code of conduct](.github/CODE_OF_CONDUCT.md) · [Changelog](.github/CHANGELOG.md)

## Related <a href="https://www.oria.one/">Oria</a> repositories

- [Oria Convert Word to PowerPoint Claude Skills](https://github.com/ArsenOria/oria-word-to-powerpoint-skills) — Prepare a traceable outline before designing a new deck.
- [Oria PowerPoint Workflows](https://github.com/andreworia/claude-pptx-skills) — Find related PowerPoint templates and OOXML workflows.

## License

[MIT](LICENSE). See [NOTICE](NOTICE) for attribution and third-party notices.

---

<p align="center"><a href="https://www.oria.one/">Oria</a> · <a href="https://www.oria.one/docs">Help Center</a></p>
