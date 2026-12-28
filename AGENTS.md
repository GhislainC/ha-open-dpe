# Instructions for coding agents

Home Assistant custom integration showing the Tempo colour forecast of
open-dpe.fr: the probable colour of EDF Tempo days several days ahead.

[CONTRIBUTING.md](CONTRIBUTING.md) applies to you too: read it before changing
anything.

## Layout

In `custom_components/open_dpe/`:

- `api.py`: download and parse the feed, without Home Assistant.
- `coordinator.py`: poll the feed, keep the last good forecast, Tempo days.
- `sensor.py` and `entity.py`: the entities.
- `config_flow.py`, `diagnostics.py`, `const.py`.

The documentation site is in `docs/en/` and `docs/fr/`, with its navigation in
`zensical.toml` and `zensical.fr.toml`.

## Commands

```shell
uv run pytest                                   # all tests
uv run pytest tests/test_sensor.py -k NAME   # some tests
uv run prek run --all-files                     # lint, format, type check
uv run --group docs zensical build --clean --strict                      # documentation
uv run --group docs zensical build --clean --strict -f zensical.fr.toml  # in French
uv run python -m scripts.demo start             # a throwaway Home Assistant
```

Always go through `uv run`, never a global Python or `pip`. The tests and `prek`
must pass before you say the work is done. Say what you did not run.

## Guides

Read the guide before doing what it covers. They are agent skills, in
`.claude/skills/` (`.agents/skills/` is the same folder).

- [Test in Home Assistant](.claude/skills/test-in-home-assistant/SKILL.md): the
  demo instance, a development instance, or a real installation.
- [Take screenshots](.claude/skills/take-screenshots/SKILL.md): for the
  documentation, the README or a pull request.
- [Follow up a pull request](.claude/skills/follow-up-pull-request/SKILL.md):
  checks and review comments.
- [Fix an upstream break](.claude/skills/fix-upstream-break/SKILL.md): the tests
  fail on a new Home Assistant.
- [Release](.claude/skills/release/SKILL.md): for the maintainer.
- [Update from the template](.claude/skills/update-from-template/SKILL.md): the
  files shared between integrations.
- [Fix a changed feed](.claude/skills/fix-changed-feed/SKILL.md): the site no
  longer serves the expected data.

## A real Home Assistant

- Try a change in the demo instance first, which is yours to break.
- Someone's own installation, the one which runs their home: read from it only
  when they ask you to test there. Ask before each write: installing files,
  restarting, creating or changing anything.
- Stop only the processes which you started.

## Python and Home Assistant

- Python 3.14: `except A, B:` without parentheses is valid. Do not "fix" it.
- The code must work on both the oldest supported Home Assistant (`hacs.json`)
  and the one of `uv.lock`. Check APIs in the installed source, under `.venv`,
  rather than from memory.
- The integration is asynchronous: no blocking input or output in the event loop.
- Add no runtime requirement without the user's agreement.
- Comments say why, not what. Follow the style of the surrounding code.

## Do not

- Change `version` in `manifest.json`.
- Edit `uv.lock` by hand: `uv` writes it.
- Weaken, skip or delete a test to make it pass.
- Replace the commit SHA of a GitHub Action with a tag.
- Use the network in tests.

## Rules of this integration

- Entity IDs, states (`bleu`, `blanc`, `rouge`) and attribute names are used in
  people's automations: changing one is a breaking change.
- A Tempo day starts at 6:00 local time. Use `tempo_day()` of `coordinator.py`,
  never today's date.
- An unexpected feed is an error, never a guess (`parse_forecast` in `api.py`).
- The last good forecast stays usable for 24 hours.
- Do not poll the site more often.
- `tests/fixtures/tempo_days.json` is a real answer of the site: do not edit it
  to suit a test.
- Keep the attribution of the data (CC BY 4.0).

## Documentation

Follow *Documentation* in [CONTRIBUTING.md](CONTRIBUTING.md). In short:

- The README stays a short presentation. Details go in `docs/`.
- English and French change together.
- Write for beginners: the user interface first, then YAML.
- Run every example before stating its result. Do not invent output.
- Screenshots come from the demo instance, never from the user's.

## Shared files

The workflows, the guides, `scripts/demo/` (except the scenario and its
configuration) and most of the tooling come from
[ha-integration-template](https://github.com/GhislainC/ha-integration-template).
Before changing one, read the `update-from-template` guide.

**Improve the template, not only this repository**, when a new feature or a fix
would help every integration: a script, a check, a workflow, a guide, a rule.
Make it in the template, then bring it here. When you cannot (no access, or not
asked to push), say that it belongs there.

## Git and GitHub

- Never commit to `main`.
- Do not commit, push, open issues or pull requests, comment or publish a release
  unless the user asks for it.
- In a pull request, keep the sections of the template and report only the tests
  which were run.
- Tick exactly one box under *Type of change*, and in the checklist only what was
  done. Leave the box about reviewing the change to the person.
- Never invent a screenshot: say that one is missing.
