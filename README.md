# Creator Skills for Codex

This repository contains 16 reusable skills for Codex. Each skill has a `SKILL.md` that describes when to use it, what it needs, and how to verify its output. Skills can be added when starting a project or adopted later to work with an existing codebase, design, or production workflow.

## Skill catalog

| Skill | When to use it |
| --- | --- |
| [Project management](manage-project/SKILL.md) | Turn a requested change into a plan, carry it through, and record what was verified. Scale the planning effort to the task. |
| [Project memory](brain/SKILL.md) | Resume work from a checkpoint that records decisions, completed work, open issues, and the next action. |
| [AI resource usage](optimize-ai-credits/SKILL.md) | Choose tools, reasoning effort, and verification steps according to the task's complexity, risk, and budget. |
| [GitHub CI/CD](setup-github-ci-cd/SKILL.md) | Run tests and builds on pushes and pull requests, diagnose failing checks, and gate authorized deployments on a tested revision. |
| [Push reviews](review-push/SKILL.md) | Explain the changes in a GitHub branch push and produce an English PDF in `Code_Review/`. |
| [Security audits](audit-project-security/SKILL.md) | Review administrative access, credentials handling, database permissions, and isolation between customer accounts. |
| [UI and UX design](design-professional-ui/SKILL.md) | Improve navigation, component consistency, responsive layouts, and accessibility while preserving a product's visual identity. |
| [Web design with Blender](design-blender-web/SKILL.md) | Create a product render, animated hero, or interactive 3D scene and integrate it into a website. |
| [Professional branding](create-professional-branding/SKILL.md) | Turn a positioning brief into a logo, color palette, typography, brand guidelines, and production assets. |
| [Figma resumes](create-ats-cv-figma/SKILL.md) | Design an editable resume and an applicant tracking system (ATS) version. Check the reading order in the exported PDF. |
| [3D printing](create-printable-3d-model/SKILL.md) | Model a dimensioned part, choose assembly clearances, export an STL, and inspect its geometry before slicing. |
| [Local TikTok video production](create-tiktok-video-json/SKILL.md) | Produce 60–90 second videos from a brief or PDF using local models or Blender. Use Buffer when a draft, schedule, or publication is requested. |
| [French proofreading in Safari](create-local-french-proofreader/SKILL.md) | Build a local Grammalecte userscript for supported Projet Voltaire exercises. Press H to briefly underline detected errors. |
| [Desktop app distribution](distribute-trusted-app/SKILL.md) | Prepare Windows and macOS downloads, including packaging, signing, notarization, and installation checks. |
| [Python-to-Rust migration](migrate-python-to-rust/SKILL.md) | Profile representative workloads, select a migration candidate, and verify behavior and performance across the Python/Rust boundary. |
| [SEO and paid search](optimize-seo-sea/SKILL.md) | Audit search visibility, campaigns, conversion measurement, and acquisition costs using site evidence and account data. |

## Install skills

For a shared project, copy each selected skill directory into `<project>/.agents/skills/` and commit it with the project. Include the whole directory so that scripts, templates, references, and agent configuration remain available. On Windows, the same layout works with File Explorer.

For a personal installation, use `~/.agents/skills/` on macOS or Linux, or `.agents\skills\` under your Windows user profile. Choose one location per skill to keep its active version easy to identify.

### Copy all skills on macOS or Linux

Run this block from the root of a fresh checkout. Set `PROJECT_DIR` to an existing project. It copies each skill into its own directory and skips any destination that already exists.

```sh
(
  set -eu
  PROJECT_DIR="/path/to/your-project"

  if [ ! -d "$PROJECT_DIR" ]; then
    printf 'Project directory does not exist: %s\n' "$PROJECT_DIR" >&2
    exit 1
  fi
  if [ ! -f ./manage-project/SKILL.md ]; then
    printf 'Run this command from the root of the skills repository.\n' >&2
    exit 1
  fi

  mkdir -p "$PROJECT_DIR/.agents/skills"
  for manifest in ./*/SKILL.md; do
    source_dir=${manifest%/SKILL.md}
    skill=${source_dir##*/}
    destination="$PROJECT_DIR/.agents/skills/$skill"
    if [ -e "$destination" ] || [ -L "$destination" ]; then
      printf 'Keeping existing skill: %s\n' "$skill"
      continue
    fi
    cp -R "$source_dir" "$destination"
    printf 'Installed: %s\n' "$skill"
  done
)
```

Open the target project in Codex and ask it to list the available skills and their `SKILL.md` locations. For one-time use, give Codex the path to a skill in an accessible checkout.

## Use a skill

Type the skill name with a dollar sign in a Codex conversation. Describe the outcome and any constraints. For example:

```text
Use $design-professional-ui to improve the checkout form. Keep the existing
visual identity, make validation errors accessible, and check the mobile layout.
```

For recurring work, add a short instruction to the target project's `AGENTS.md`. A project might use “Apply `setup-github-ci-cd` when changing the build pipeline or verifying a GitHub push.” This repository's own [project instructions](AGENTS.md) cover maintenance of the collection.

### Project management, resource usage, and memory

The three skills below include activation helpers. From the target project root, run the commands for the behaviors you want to adopt. Each helper uses Python 3.9+ and preserves existing project instructions.

```sh
python3 .agents/skills/manage-project/scripts/activate.py --project .
python3 .agents/skills/optimize-ai-credits/scripts/activate.py --project .
python3 .agents/skills/brain/scripts/activate.py --project .
```

- **Project management.** After activation, ordinary requests such as “Fix this bug” include planning and verification appropriate to the task. Ask for “plan only” when you want to review the approach first.
- **Resource usage.** The skill reuses existing evidence and scales work to uncertainty. To report spending or savings, use measurements from the runtime or provider. See the [measurement guide](optimize-ai-credits/references/measurement-and-budgets.md) and [usage record template](optimize-ai-credits/assets/efficiency-record.template.md).
- **Memory.** Use an authorized shared record, such as an existing Notion workspace, or a local checkpoint such as `PROJECT_BRAIN.md`. Record the decisions and evidence needed to resume the task. See the [local checkpoint guide](brain/references/local-checkpoint.md) and [checkpoint template](brain/assets/project-brain.template.md).

### GitHub checks and code reviews

To adopt CI, ask Codex to run the project's real test and build commands on pushes and pull requests. Required checks should fail when an essential test fails or is skipped. Confirm the result against the intended commit in GitHub Actions. Projects with an existing pipeline can preserve it and add missing coverage. The skill includes a [workflow generator](setup-github-ci-cd/references/workflow-scaffold.md) and a [project instruction template](setup-github-ci-cd/assets/project-instructions.template.md).

To generate a review PDF after a branch push, install the review workflow in the **target repository**. From its root, preview the files and then apply the installation:

```sh
python3 .agents/skills/review-push/scripts/install.py --project .
python3 .agents/skills/review-push/scripts/install.py --project . --apply
```

The installer adds `.github/workflows/code-review.yml`, supporting files in `.code-review/`, and the `Code_Review/` directory. It preserves existing files and flags conflicting versions for manual review.

1. In GitHub's **Settings → Secrets and variables → Actions**, add the repository secret `OPENAI_API_KEY` and the repository variable `OPENAI_REVIEW_MODEL`. Use a model available to the account that supports the Responses API and structured outputs.
2. Inspect the exclusions and size limits in `.code-review/config.json`. The workflow sends selected source excerpts to the API, and usage is billed to the configured account.
3. Enable Actions, check the permissions needed to save reports, and push the workflow to the branches you want to cover.
4. Open an actual workflow run, inspect its PDF, and confirm where it was saved. If branch protection blocks the report commit, download the workflow artifact before it expires or use the project's pull request process.

Each review covers a branch push. Tag-only pushes and earlier repository history are outside the default workflow. [Review integration guide](review-push/references/integration.md)

### Engineering and distribution

- **Security audit.** Ask Codex to review secrets handling, privileged operations, database policies, and account isolation. Supply the source and authorized access to services whose live configuration needs verification. The English report distinguishes findings supported by source from checks that require a running environment.
- **Python-to-Rust migration.** Start with representative inputs and an observable baseline. The static inventory below uses Python 3.9+ and does not execute the scanned modules. Use profiling to select a candidate, then test parity, latency, throughput, and memory under equivalent workloads. Implementation requires a compatible Rust toolchain, Python environment, and packaging tools.
- **Desktop distribution.** Specify the target operating systems, installer formats, and download channel. Packaging and installation checks require the relevant build tools and test environments. Signed releases also require access to the appropriate Windows signing identity or Apple Developer ID and notarization service.

```sh
python3 .agents/skills/migrate-python-to-rust/scripts/inventory_python.py .
```

### Design, branding, and resumes

For UI work, provide the existing design or a brief and a way to preview the result. For a Blender website, provide the site source and a working Blender MCP connection. Ask for a mobile layout, reduced-motion behavior, and a performance budget alongside the scene or render. [Blender connection guide](design-blender-web/references/blender-mcp-workflow.md) · [Web integration guide](design-blender-web/references/web-integration.md)

For branding, supply the audience, intended applications, and any approved assets. The release checker inspects declared contrast pairs and SVG exports. Review the rendered result at its intended sizes and confirm asset rights before delivery. [Brand system template](create-professional-branding/assets/brand-system.template.json)

```sh
python3 .agents/skills/create-professional-branding/scripts/check_brand.py Branding/example-brand/v001/brand-system.json --release
```

For resumes, provide approved candidate information, the target role, and a photo if appropriate. Ask for an editable Figma file, a single-column ATS version, and a check of the actual PDF's text and reading order. Editing requires Figma access and suitable fonts. The PDF tools use Python 3.9+, pypdf, and ReportLab. [Figma plugin](plugin://figma@openai-curated-remote)

### SEO and paid search

Provide the site, business goals, and available Search Console, analytics, advertising, or CRM exports. Specify “audit only” for a report or identify which changes Codex may apply. Changes to live campaigns, tracking, and spending require the relevant account permissions and authorization.

The offline tool below calculates weighted metrics such as cost per click, conversion rate, and cost per acquisition from a normalized JSON export. It uses Python 3.9+ and keeps currencies, reporting periods, and attribution bases distinct. [Data contract](optimize-seo-sea/references/measurement-and-experiments.md) · [Example input](optimize-seo-sea/assets/example-search-metrics.json)

```sh
python3 .agents/skills/optimize-seo-sea/scripts/analyze_search_metrics.py normalized-search-data.json
```

### Local video production

Ask for a 60–90 second vertical video and specify the audience, visual style, narration language, and deliverable. For a plan alone, request “JSON only.” The local pipeline uses Qwen for document planning, Kokoro for narration, SD1.5 for illustrations, and optionally Wan for animated footage. Pillow and FFmpeg handle subtitles and assembly. Download the dependencies and model weights before working offline. Review the model licenses and hardware requirements. [Runtime guide](create-tiktok-video-json/references/direct-runtime.md) · [Models and licenses](create-tiktok-video-json/references/free-models.md)

To turn a PDF into up to six illustrated episodes, run the following from the target project. The local pipeline supports Python 3.10–3.13 and recommends 3.12. Scanned PDFs also require Tesseract and the relevant language data.

```sh
skill=.agents/skills/create-tiktok-video-json
python3 "$skill/scripts/setup_local_models.py" --install --with-pdf --with-image
python3 "$skill/scripts/setup_local_models.py" --download voice,planner
python3 "$skill/scripts/setup_local_models.py" --download image
"$skill/.runtime/venv/bin/python" "$skill/scripts/pdf_to_videos.py" source.pdf \
  --output-dir TikTok_Videos/example-series/v001 --style cartoon_2d \
  --visual-mode image_motion --max-videos 6 --render
```

Available styles include `realistic_person`, `realistic_scene`, `cartoon_2d`, and `cartoon_3d`. The `image_motion` mode adds camera movement to still illustrations. The `video` mode requires video dependencies and the Wan model. On Mac, this implementation requires at least 32 GB of unified memory for Wan. Review episode references, narration, subtitles, and the rendered MP4 before delivery. [PDF series guide](create-tiktok-video-json/references/pdf-series.md)

To validate and render an existing plan:

```sh
skill=.agents/skills/create-tiktok-video-json
python3 "$skill/scripts/validate_video.py" video-plan.json --require-professional --json
"$skill/.runtime/venv/bin/python" "$skill/scripts/render_local.py" video-plan.json \
  --output-dir TikTok_Videos/example-video/v001/production --run
```

For Blender animation, request `blender_mcp` and connect Blender through a compatible MCP server. Prepare and time the narration, render the shots in Blender, register the resulting clips, and assemble them locally. For PDF series, generate plans with `--visual-mode blender_mcp` and render each episode through the connected session. The offline planner's `--render` flag is for local model workflows. [Blender production guide](create-tiktok-video-json/references/blender-production.md) · [Example 75-second plan](create-tiktok-video-json/assets/example-blender-75s.json) · [Vector prototype renderer](create-tiktok-video-json/references/local-rendering.md)

To distribute completed videos, request a Buffer draft, queue entry, scheduled post, or immediate publication. Specify the account, selected video, caption, and timing. The integration requires a connected account with the appropriate permissions. Only the selected final media and post content are sent. [Buffer plugin](plugin://buffer@openai-curated-remote)

### Printable models

Describe the part's function, dimensions, material, and fit. For example, request a 40 × 20 × 3 mm mounting plate with two screw holes spaced 24 mm apart. A compatible CAD tool produces the editable model and STL. The following read-only check uses Python 3.9+:

```sh
python3 .agents/skills/create-printable-3d-model/scripts/inspect_stl.py mounting-plate.stl \
  --units mm --expected-mm 40 20 3 --tolerance-mm 0.01
```

The tolerance applies to the exported bounding box. Inspect holes, walls, orientation, and sliced layers separately. Use the actual printer profile and a measured test print to validate assembly fit.

### French proofreading in Safari

The proofreader bundles Grammalecte rules and dictionaries into a local userscript for supported Projet Voltaire exercise layouts. Press H to analyze the current sentence and underline detected errors for 800 milliseconds. The script preserves the exercise text and leaves answer submission to the user.

```sh
python3 .agents/skills/create-local-french-proofreader/scripts/build.py \
  --download-engine --output-dir Local_French_Helper/v001 --hotkey h
```

Build with Python 3.9+ and a local Grammalecte package or an initial download. Import the generated `voltaire-local.user.js` into Userscripts on macOS, enable one version, check site permissions on the exercise host, and reload the page. Verify targeting on an actual exercise. An empty result means the engine detected no errors. [Userscripts for Safari](https://github.com/quoid/userscripts) · [Installation and verification](create-local-french-proofreader/references/safari-installation.md)

## Update or remove skills

Compare the source directory with the installed copy and merge updates that apply to the project. Preserve local changes and commit the selected version when sharing it with a team. For push reviews, update the installed workflow and `.code-review/` files separately from the skill directory.

To remove a skill, delete its installed copy and adjust project instructions that reference it. Workflows, reports, and other files it previously generated have their own lifecycle. To stop automated reviews, disable or remove the installed GitHub Actions workflow.

## Codex documentation

- [Create and use skills](https://developers.openai.com/codex/skills/)
- [Installation locations and scope](https://developers.openai.com/api/reference/cli)
- [Project instructions with AGENTS.md](https://developers.openai.com/codex/guides/agents-md/)
