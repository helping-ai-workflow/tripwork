"""One body font for the measurements that depend on it, whatever system-ui is on the machine."""

# The body font the pixel comparisons pin. --f-body starts with system-ui, which each machine
# resolves itself (Inter in one sandbox, DejaVu Sans on CI's ubuntu-24.04): the font sets
# how tall the day's list is, so where 'deep' comes to rest, so the sub-pixel phase the two
# builds' antialiased edges are drawn at. On system-ui the 360 'deep' state measured max 17
# in one place and 28 on CI with the same code (2026-11-19, 8 red runs). Both fonts here
# come with Playwright's install-deps (fonts-dejavu-core, fonts-wqy-zenhei). The reader's
# own font stack is unchanged; only the tests that call pin_body_font pin it.
PINNED_FONT = '"DejaVu Sans","WenQuanYi Zen Hei",sans-serif'
_PIN_FONT_JS = ("new MutationObserver((m,o)=>{if(!document.head)return;const s=document.createElement('style');"
                f"s.textContent=':root{{--f-body:{PINNED_FONT} !important}}';"
                "document.head.appendChild(s);o.disconnect()}).observe(document,{childList:true,subtree:true})")


def pin_body_font(target):
    """Pin --f-body on a context or a page, from before its first layout: call before goto."""
    target.add_init_script(_PIN_FONT_JS)
