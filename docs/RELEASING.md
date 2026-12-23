# Releasing Chalkcast

The distribution name is `chalkcast-video`. The Python import and CLI are both `chalkcast`. PyPI already has a separate `chalkcast` project, so use the distribution name exactly as written.

## Build and verify

From the repository root, activate a clean Python 3.11+ virtual environment and install the test and build tools. Native rendering dependencies are listed in the [manual](MANUAL.md#install).

~~~shell
python -m pip install -e ".[test,release]"
python -m chalkcast.docsgen
chalkcast doctor
python -m pytest
python -m build
python -m twine check --strict dist/*
~~~

For 0.1.0, `dist/` should contain `chalkcast_video-0.1.0-py3-none-any.whl` and `chalkcast_video-0.1.0.tar.gz`. Smoke-test the wheel in another virtual environment from a directory outside the checkout. Run `chalkcast --version`, `chalkcast doctor`, and a draft render. For later releases, update the version in `pyproject.toml`, update the changelog, and build into a directory containing that release's files only.

## Upload to GitHub

Use the `main` branch at [andromechanic/Chalkcast](https://github.com/andromechanic/Chalkcast). If your checkout has no `origin` yet, add the SSH remote below. Authenticate with the GitHub account that owns the repository.

~~~shell
git remote add origin git@github.com:andromechanic/Chalkcast.git
git push -u origin main
~~~

Check the README image, documentation links, and example downloads on GitHub. The included Actions workflow tests Windows, macOS, and Linux and builds distributions without publishing them. A GitHub release can attach the two distribution files and use the changelog entry as its notes.

## Upload to PyPI

Publish the GitHub repository first so the image and documentation links in the PyPI description can resolve. Use a PyPI API token through Twine's prompt or a configured keyring. Upload only the wheel and source distribution for the release you reviewed. [Python Packaging User Guide](https://packaging.python.org/en/latest/tutorials/packaging-projects/#uploading-the-distribution-archives)

~~~shell
python -m twine upload dist/chalkcast_video-0.1.0-py3-none-any.whl dist/chalkcast_video-0.1.0.tar.gz
~~~

After uploading, install `chalkcast-video==0.1.0` from PyPI in a new virtual environment and run `chalkcast --version` and `chalkcast doctor`.
