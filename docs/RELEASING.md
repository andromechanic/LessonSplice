# Releasing LessonSplice

The PyPI distribution, Python import, and CLI are all named `lessonsplice`.

## Build and verify

From the repository root, activate a clean Python 3.11+ virtual environment and install the test and build tools. Native rendering dependencies are listed in the [manual](MANUAL.md#install).

~~~shell
python -m pip install -e ".[test,release]"
python -m lessonsplice.docsgen
lessonsplice doctor
python -m pytest
python -m build
python -m twine check --strict dist/*
~~~

For 0.1.0, `dist/` should contain `lessonsplice-0.1.0-py3-none-any.whl` and `lessonsplice-0.1.0.tar.gz`. Smoke-test the wheel in another virtual environment from a directory outside the checkout. Run `lessonsplice --version`, `lessonsplice doctor`, and a draft render. For later releases, update the version in `pyproject.toml`, update the changelog, and build into a directory containing that release's files only.

## Upload to GitHub

Create or rename the GitHub repository to [andromechanic/LessonSplice](https://github.com/andromechanic/LessonSplice) before pushing the `main` branch. If your checkout has no `origin` yet, add the SSH remote below. Use the personal SSH identity for that GitHub account.

~~~shell
git remote add origin git@github.com:andromechanic/LessonSplice.git
git push -u origin main
~~~

Check the README image, documentation links, and example downloads on GitHub. The included Actions workflow tests Windows, macOS, and Linux and builds distributions without publishing them. A GitHub release can attach the two distribution files and use the changelog entry as its notes.

## Upload to PyPI

Publish the GitHub repository first so the image and documentation links in the PyPI description can resolve. Use a PyPI API token through Twine's prompt or a configured keyring. Upload only the wheel and source distribution for the release you reviewed. [Python Packaging User Guide](https://packaging.python.org/en/latest/tutorials/packaging-projects/#uploading-the-distribution-archives)

~~~shell
python -m twine upload dist/lessonsplice-0.1.0-py3-none-any.whl dist/lessonsplice-0.1.0.tar.gz
~~~

After uploading, install `lessonsplice==0.1.0` from PyPI in a new virtual environment and run `lessonsplice --version` and `lessonsplice doctor`.
