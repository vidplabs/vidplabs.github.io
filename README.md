# Vidp website

Source for the [official Vidp website](https://vidplabs.github.io/). It is a static HTML, CSS, and JavaScript site with no build step.

```sh
python3 -m http.server --directory site 3000
```

Open `http://localhost:3000/`. GitHub Pages publishes only `site/` from `main`; public asset URLs stay the same when files move inside this repository.

For local validation, install `html5lib==1.1` and run `python3 scripts/check-site.py`. The GitHub Actions check also verifies the pinned Font Awesome stylesheet's checksum.

Keep the current macOS floor in the homepage requirements line. The support section refers to that line, and the app's source and license are documented in the [Vidp repository](https://github.com/vidplabs/vidp).
