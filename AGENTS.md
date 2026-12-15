# Pawify

This repository ships a portable agent skill for four-state pet avatars.
The skill in `skills/pawify/` must work when installed without this repository.
Use `./pawify --help` for the CLI and `python3 -m unittest discover -s tests -v`
for offline tests. Tests require FFmpeg and ffprobe. Keep model downloads and
real GPU renders separate from CI. Only commit publishable demo assets with
documented sources. Do not commit raw personal pictures, credentials, weights,
machine paths, or intermediate renders.

TODO when adding an inference target — document exactly which hardware ran it
and verify all four clips on that target before claiming support.
