# The official CETECH mark (same geometry as the site), as SVG strings.
C='M0 50a39 51 0 1 0 78 0a39 51 0 1 0-78 0ZM21 50a18 32 0 1 0 36 0a18 32 0 1 0-36 0Z'
L=['M87 0h60v18h-39v23h33v18h-33v23h39v18h-60Z','M156 0h120v18h-39v23h33v18h-33v23h39v18h-60v-82h-17v82h-21v-82h-22Z','M372 0h21v41h29v18h-29v41h-21Z']
CLIP='<clipPath id="o" clipPathUnits="userSpaceOnUse"><rect x="-2" y="-4" width="52" height="108"/><rect x="48" y="-4" width="34" height="37"/><rect x="48" y="67" width="34" height="37"/></clipPath>'
def mark(ink,bar):
    ring=f'<path clip-path="url(#o)" fill-rule="evenodd" d="{C}"/>'
    return f'<g fill="{ink}">{ring}<path d="{L[0]}"/><path d="{L[1]}"/><g transform="translate(285)">{ring}</g><path d="{L[2]}"/></g><rect x="422" width="30" height="100" fill="{bar}"/>'
