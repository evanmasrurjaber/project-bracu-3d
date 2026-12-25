# Instructions for coding agents

Start with `docs/HANDOVER.md` (setup, pipeline, what to improve and in which order), then `docs/FILM.md` for the title film.

House rules

- Keep the credit to evanmasrurjaber in every file that carries it. Never add credits, signatures or co-author lines for tools or agents
  to commits, files or the page.
- Only the campus inside the boundary is coloured. Everything outside stays white.
- Accuracy first: change shapes only with a photograph, drawing or measurement to back it, compared from a matched camera
  (`build/pose.py`, `build/croppose.py`, `build/scene.py --poses`).
- Never commit photographs, drawings or video frames made by others. Keep them in `reference/`, which git ignores.
- Never put two faces on the same plane: the light calculation turns them black. Use `Geo.prism` or a gap of 1 cm.
- After any change of geometry run the whole light calculation again; the viewer needs one light value per corner.
