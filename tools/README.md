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

Give a definition, proposition, theorem, proof, or titled section a unique
`label` to link to it from elsewhere in the same article.

```xml
<p>We will use <ref to="similarity"/> below.</p>
<proposition label="similarity">
  Similar matrices have the same characteristic polynomial.
</proposition>
```

The exporter turns the reference into a link with the target's current
number, such as “Proposition 2.1”, or “Proof” for an unnumbered proof.
References can appear before or after the target. Labels can contain ASCII
letters, digits, underscores, hyphens, periods, and colons. The exporter
reports duplicate anchors and unresolved targets with their source line.
