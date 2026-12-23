# Release notes

One file per release, `X.Y.Z.md` (a pre-release: `X.Y.Z-alpha.N.md`), the
text of the GitHub release "SecretSpace for Linux X.Y.Z". Add it in the
pull request that bumps `sourceFiles/version.py`: the release workflow
(`.github/workflows/release.yml`) refuses a tag whose notes are missing or
empty, and a test checks the current version has them.

Markdown, as GitHub shows it: what is new, how to update, and which server
and apps it works with.
