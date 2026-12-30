\usepackage[margin=0.4in,includefoot]{geometry}
# LaTeX Preamble

The pinned template renderer extracts this LaTeX block for the combined PDF.

```latex
% The methodology uses amsmath equations.
\usepackage{amsmath}
% Template replaces the Markdown heading with the bibliography in the PDF.
\renewcommand{\bibsection}{\section{\refname}\label{sec:references}}
```
