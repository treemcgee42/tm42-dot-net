# Site build tools

Install uv to build XML math essays with `make`. The exporter declares its
Python dependencies inline, and uv installs them on the first run.

Run the exporter directly to preview the generated HTML on stdout.

```sh
uv run --script tools/math_exporter.py essays/math/jordan-decomposition.xml
```

To build just that page, run `make out/essays/math/jordan-decomposition.html`.
Place XML math essays in `essays/math/`. Make writes their HTML to `out/essays/math/`.

## Math article format

```xml
<math-article version="1" title="Example">
  <definition>
    A unit vector <m>v</m> satisfies <eq>\lVert v\rVert = 1.</eq>
  </definition>
</math-article>
```

Use `m` for inline TeX and `eq` for display TeX. Use `definition`,
`proposition`, `theorem`, and `proof` for mathematical sections. XML escaping still
applies inside TeX, so write `&lt;` and `&amp;` for literal less-than signs
and ampersands.

Use `<section title="The outer structure">` to group content under a visible
numbered heading. Definitions, propositions, and theorems share a counter
within their nearest titled section. For example, the first statement in
section 2 could be “Proposition 2.1.” Statements outside titled sections
share a separate sequence starting at 1. Proofs are unnumbered.
